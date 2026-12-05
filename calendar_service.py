import os
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# ขอแค่สิทธิ์อ่าน + สร้าง event ถ้าจะลบ/แก้ให้ใช้ calendar แทน calendar.readonly
SCOPES = ["https://www.googleapis.com/auth/calendar"]
BASE_DIR = Path(__file__).parent

def get_calendar_service():
    creds = None
    token_path = BASE_DIR / "token.json"
    creds_path = BASE_DIR / "credentials.json"

    # 1. ถ้าเคย login แล้ว ใช้ token เก่า
    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)

    # 2. ถ้า token หมดอายุ / ยังไม่มี ให้ login ใหม่
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(creds_path), SCOPES)
            creds = flow.run_local_server(port=0)
        # เก็บ token ไว้ใช้รอบหน้า ไม่ต้อง login ซ้ำ
        token_path.write_text(creds.to_json(), encoding="utf-8")

    return build("calendar", "v3", credentials=creds)

if __name__ == "__main__":
    service = get_calendar_service()
    print("เชื่อมต่อสำเร็จ:", service)