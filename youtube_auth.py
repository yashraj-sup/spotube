import json
import os

from dotenv import load_dotenv
from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

load_dotenv()

TOKEN_FILE = "youtube_tokens.json"
SCOPES = ["https://www.googleapis.com/auth/youtube"]
REDIRECT_URI = "http://localhost:8888/"


def build_client_config():
    client_id = os.getenv("youtube_client_id")
    client_secret = os.getenv("youtube_client_secret")
    if not client_id or not client_secret:
        print("check youtube_client_id and youtube_client_secret in .env file")
        return None
    return {
        "installed": {
            "client_id": client_id,
            "client_secret": client_secret,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
            "redirect_uris": [REDIRECT_URI],
        }
    }


def load_credentials():
    if not os.path.exists(TOKEN_FILE):
        return None
    with open(TOKEN_FILE, "r", encoding="utf-8") as file:
        token_info = json.load(file)
    return Credentials.from_authorized_user_info(token_info, SCOPES)


def save_credentials(credentials):
    with open(TOKEN_FILE, "w", encoding="utf-8") as file:
        file.write(credentials.to_json())


def get_youtube_credentials():
    credentials = load_credentials()
    if credentials and credentials.valid:
        return credentials
    if credentials and credentials.expired and credentials.refresh_token:
        try:
            credentials.refresh(Request())
            save_credentials(credentials)
            return credentials
        except RefreshError:
            pass
    client_config = build_client_config()
    if client_config is None:
        return None
    flow = InstalledAppFlow.from_client_config(client_config, SCOPES)
    credentials = flow.run_local_server(port=8888)
    save_credentials(credentials)
    return credentials


if __name__ == "__main__":
    if get_youtube_credentials():
        print("youtube credentials ready:", TOKEN_FILE)
