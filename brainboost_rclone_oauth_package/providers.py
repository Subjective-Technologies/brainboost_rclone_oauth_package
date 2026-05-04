from typing import Iterable, Optional

from .oauth_flow import OAuthPKCEFlow, OAuthTokenResult


class DropboxOAuth:
    def __init__(
        self,
        client_id: str,
        client_secret: Optional[str] = None,
        scopes: Optional[Iterable[str]] = None,
        redirect_host: str = "127.0.0.1",
        redirect_port: int = 53682,
        logger: Optional[callable] = None,
    ):
        self.flow = OAuthPKCEFlow(
            auth_url="https://www.dropbox.com/oauth2/authorize",
            token_url="https://api.dropboxapi.com/oauth2/token",
            client_id=client_id,
            client_secret=client_secret,
            scopes=scopes,
            redirect_host=redirect_host,
            redirect_port=redirect_port,
            extra_auth_params={"token_access_type": "offline"},
            logger=logger,
        )

    def authorize(self) -> OAuthTokenResult:
        return self.flow.run_local_server()


class GoogleDriveOAuth:
    def __init__(
        self,
        client_id: str,
        client_secret: Optional[str] = None,
        scopes: Optional[Iterable[str]] = None,
        redirect_host: str = "127.0.0.1",
        redirect_port: int = 53683,
        logger: Optional[callable] = None,
    ):
        drive_scopes = scopes or ["https://www.googleapis.com/auth/drive.readonly"]
        self.flow = OAuthPKCEFlow(
            auth_url="https://accounts.google.com/o/oauth2/v2/auth",
            token_url="https://oauth2.googleapis.com/token",
            client_id=client_id,
            client_secret=client_secret,
            scopes=drive_scopes,
            redirect_host=redirect_host,
            redirect_port=redirect_port,
            extra_auth_params={
                "access_type": "offline",
                "prompt": "consent",
            },
            logger=logger,
        )

    def authorize(self) -> OAuthTokenResult:
        return self.flow.run_local_server()
