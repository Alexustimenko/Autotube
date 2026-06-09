"""OAuth helper for the official YouTube Data API."""

from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from config import CLIENT_SECRET_FILE, SCOPES, TOKEN_FILE, project_path


def get_youtube_service():
    """Authorize locally with OAuth and return a YouTube Data API service."""
    creds = None
    token_path = project_path(TOKEN_FILE)
    client_secret_path = project_path(CLIENT_SECRET_FILE)

    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)

    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())

    if not creds or not creds.valid:
        if not Path(client_secret_path).exists():
            raise FileNotFoundError(
                "client_secret.json is missing. Download an OAuth Desktop App client "
                "secret from Google Cloud Console and place it in the project root."
            )

        flow = InstalledAppFlow.from_client_secrets_file(str(client_secret_path), SCOPES)
        creds = flow.run_local_server(port=0)

    token_path.write_text(creds.to_json(), encoding="utf-8")

    return build("youtube", "v3", credentials=creds)
