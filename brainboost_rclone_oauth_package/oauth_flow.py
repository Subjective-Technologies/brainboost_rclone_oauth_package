import base64
import hashlib
import json
import os
import threading
import time
import urllib.parse
import webbrowser
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Dict, Iterable, Optional

import requests


@dataclass
class OAuthTokenResult:
    access_token: str
    refresh_token: Optional[str]
    expires_in: Optional[int]
    token_type: Optional[str]
    scope: Optional[str]
    raw: Dict[str, object]


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def generate_pkce_pair() -> tuple[str, str]:
    verifier = _b64url(os.urandom(32))
    challenge = _b64url(hashlib.sha256(verifier.encode("ascii")).digest())
    return verifier, challenge


class _CodeReceiver(BaseHTTPRequestHandler):
    server_version = "BrainBoostOAuth/1.0"
    code: Optional[str] = None
    state: Optional[str] = None
    error: Optional[str] = None

    def do_GET(self):  # noqa: N802 - required by BaseHTTPRequestHandler
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)
        self.code = params.get("code", [None])[0]
        self.state = params.get("state", [None])[0]
        self.error = params.get("error", [None])[0]

        body = (
            "<html><body><h2>Authorization complete.</h2>"
            "<p>You may close this window.</p></body></html>"
        )
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body.encode("utf-8"))

    def log_message(self, format: str, *args):  # noqa: A003 - matches base signature
        return


class OAuthPKCEFlow:
    def __init__(
        self,
        auth_url: str,
        token_url: str,
        client_id: str,
        client_secret: Optional[str] = None,
        scopes: Optional[Iterable[str]] = None,
        redirect_host: str = "127.0.0.1",
        redirect_port: int = 53682,
        redirect_path: str = "/callback",
        extra_auth_params: Optional[Dict[str, str]] = None,
        logger: Optional[callable] = None,
    ):
        self.auth_url = auth_url
        self.token_url = token_url
        self.client_id = client_id
        self.client_secret = client_secret
        self.scopes = [s for s in (scopes or []) if s]
        self.redirect_host = redirect_host
        self.redirect_port = int(redirect_port)
        self.redirect_path = redirect_path
        self.extra_auth_params = extra_auth_params or {}
        self.logger = logger

    def _log(self, message: str) -> None:
        if self.logger:
            try:
                self.logger(message)
                return
            except Exception:
                pass
        print(message, flush=True)

    def _build_redirect_uri(self) -> str:
        return f"http://{self.redirect_host}:{self.redirect_port}{self.redirect_path}"

    def _build_auth_url(self, state: str, code_challenge: str) -> str:
        params = {
            "response_type": "code",
            "client_id": self.client_id,
            "redirect_uri": self._build_redirect_uri(),
            "code_challenge": code_challenge,
            "code_challenge_method": "S256",
            "state": state,
        }
        if self.scopes:
            params["scope"] = " ".join(self.scopes)
        params.update(self.extra_auth_params)
        return f"{self.auth_url}?{urllib.parse.urlencode(params)}"

    def _wait_for_code(self, timeout_s: int) -> tuple[Optional[str], Optional[str]]:
        server = HTTPServer((self.redirect_host, self.redirect_port), _CodeReceiver)
        server.timeout = 1
        deadline = time.time() + timeout_s

        while time.time() < deadline:
            server.handle_request()
            handler = server.RequestHandlerClass
            code = handler.code
            error = handler.error
            state = handler.state
            if error:
                server.server_close()
                raise RuntimeError(f"OAuth error: {error}")
            if code:
                server.server_close()
                return code, state
        server.server_close()
        return None, None

    def run_local_server(self, timeout_s: int = 180) -> OAuthTokenResult:
        verifier, challenge = generate_pkce_pair()
        state = _b64url(os.urandom(16))
        auth_url = self._build_auth_url(state, challenge)

        self._log("Opening browser for OAuth login...")
        webbrowser.open(auth_url, new=1)

        code, returned_state = self._wait_for_code(timeout_s)
        if not code:
            raise RuntimeError("OAuth authorization timed out.")
        if returned_state and returned_state != state:
            raise RuntimeError("OAuth state mismatch.")

        return self.exchange_code(code, verifier)

    def exchange_code(self, code: str, verifier: str) -> OAuthTokenResult:
        payload = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": self._build_redirect_uri(),
            "client_id": self.client_id,
            "code_verifier": verifier,
        }
        if self.client_secret:
            payload["client_secret"] = self.client_secret

        response = requests.post(self.token_url, data=payload, timeout=30)
        if response.status_code >= 400:
            raise RuntimeError(
                f"Token exchange failed: {response.status_code} {response.text}"
            )
        data = response.json()
        return OAuthTokenResult(
            access_token=str(data.get("access_token", "")),
            refresh_token=data.get("refresh_token"),
            expires_in=data.get("expires_in"),
            token_type=data.get("token_type"),
            scope=data.get("scope"),
            raw=data,
        )
