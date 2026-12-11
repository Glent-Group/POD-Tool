import msal
import requests

from sharepoint_config import (
    TENANT_ID,
    CLIENT_ID,
    SITE_HOSTNAME,
    SITE_NAME
)

AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"

SCOPES = [
    "User.Read",
    "Files.ReadWrite",
    "Files.ReadWrite.All"
]


def get_token():

    app = msal.PublicClientApplication(
        CLIENT_ID,
        authority=AUTHORITY
    )

    result = app.acquire_token_interactive(
        scopes=SCOPES
    )

    return result["access_token"]


def test_sharepoint():

    token = get_token()

    headers = {
        "Authorization": f"Bearer {token}"
    }

    url = (
        f"https://graph.microsoft.com/v1.0/"
        f"sites/{SITE_HOSTNAME}:/sites/{SITE_NAME}"
    )

    response = requests.get(
        url,
        headers=headers
    )

    print("Status:", response.status_code)
    print(response.text)


if __name__ == "__main__":
    test_sharepoint()