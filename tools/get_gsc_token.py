"""
One-time helper: creates a read-only Search Console refresh token.

How to run (Windows):
  1. Install Python 3 if not installed.
  2. Open Command Prompt in the folder where this file and the downloaded
     client JSON are saved.
  3. Run:  pip install google-auth-oauthlib
  4. Run:  python get_gsc_token.py client_secret.json
     (use the exact name of the JSON file you downloaded)
  5. A browser window opens. Choose seo@kunaldabi.info and click Allow.
  6. The script saves gsc_token.json in the same folder. Keep it private.
"""

import json
import sys

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/webmasters.readonly"]


def main():
    if len(sys.argv) < 2:
        print("Usage: python get_gsc_token.py <downloaded-client-file.json>")
        sys.exit(1)

    flow = InstalledAppFlow.from_client_secrets_file(sys.argv[1], SCOPES)
    creds = flow.run_local_server(
        port=0,
        access_type="offline",
        prompt="consent",
        login_hint="seo@kunaldabi.info",
    )

    if not creds.refresh_token:
        print("No refresh token returned. Run the script again.")
        sys.exit(1)

    out = {
        "client_id": creds.client_id,
        "client_secret": creds.client_secret,
        "refresh_token": creds.refresh_token,
    }
    with open("gsc_token.json", "w") as f:
        json.dump(out, f, indent=2)

    print("Done. gsc_token.json saved in this folder.")
    print("Do not share this file. Its three values go into GitHub secrets:")
    print("  GSC_CLIENT_ID, GSC_CLIENT_SECRET, GSC_REFRESH_TOKEN")


if __name__ == "__main__":
    main()
