# brainboost_rclone_oauth_package

Shared OAuth helpers for rclone-backed BrainBoost datasources.

## Purpose
- Provide a consistent OAuth PKCE flow for cloud providers used by rclone-based datasources.
- Keep OAuth handling in datasource metadata instead of manual rclone.conf files.

## Included Providers
- Dropbox (PKCE)
- Google Drive (PKCE)

## Quick Example

```python
from brainboost_rclone_oauth_package import DropboxOAuth

oauth = DropboxOAuth(client_id="...", client_secret=None)
result = oauth.authorize()
print(result.access_token)
```

## Notes
- Uses the system browser and a local callback server.
- Tokens should be stored by the datasource that invokes the flow.
