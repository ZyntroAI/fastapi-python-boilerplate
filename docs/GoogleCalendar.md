นี่คือโค้ดเชื่อม Google Calendar ที่ใช้กับโปรเจกต์ของคุณได้เลย ใช้บัญชีเดียวกับ Gmail ที่เชื่อมอยู่ zyntro.ai.studio@gmail.com

1. เตรียมก่อนเขียนโค้ด

เข้า Google Cloud Console > เลือกโปรเจกต์
APIs & Services > Library > ค้นหา Google Calendar API > กด Enable
APIs & Services > Credentials > Create Credentials > OAuth client ID > เลือก Desktop app
โหลดไฟล์มา ตั้งชื่อเป็น credentials.json ไว้ข้างๆ โค้ด
ติดตั้ง lib
pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib
2. โค้ดเชื่อมต่อหลัก - calendar_service.py
import os
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

ขอแค่สิทธิ์อ่าน + สร้าง event ถ้าจะลบ/แก้ให้ใช้ calendar แทน calendar.readonly
SCOPES = ["https://www.googleapis.com/auth/calendar"]
BASE_DIR = Path(file).parent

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

if name == "main":
    service = get_calendar_service()
    print("เชื่อมต่อสำเร็จ:", service)
ห้าม commit credentials.json กับ token.json ขึ้น GitHub ให้ใส่ใน .gitignore ไว้
credentials.json
token.json
3. โค้ดดึงอีเวนต์รายสัปดาห์ - ใช้กับงานสรุปประจำสัปดาห์ของคุณ
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from calendar_service import get_calendar_service

def get_week_events():
    tz = ZoneInfo("Asia/Bangkok")
    now = datetime.now(tz)
    # หาวันจันทร์ - วันอาทิตย์ของสัปดาห์นี้
    start = now - timedelta(days=now.weekday())
    start = start.replace(hour=0, minute=0, second=0, microsecond=0)
    end = start + timedelta(days=7)

    service = get_calendar_service()
    events = service.events().list(
        calendarId="primary",
        timeMin=start.isoformat(),
        timeMax=end.isoformat(),
        singleEvents=True,
        orderBy="startTime",
        maxResults=100,
    ).execute().get("items", [])

    todos = []
    for e in events:
        title = e.get("summary", "(ไม่มีชื่อ)")
        start_time = e.get("start", {}).get("dateTime") or e.get("start", {}).get("date")
        todos.append(f"• {start_time} - {title}")

    return todos

if name == "main":
    for line in get_week_events():
        print(line)
4. โค้ดสร้างอีเวนต์
from calendar_service import get_calendar_service

def create_event(title, start_iso, end_iso, description=""):
    service = get_calendar_service()
    body = {
        "summary": title,
        "description": description,
        "start": {"dateTime": start_iso, "timeZone": "Asia/Bangkok"},
        "end": {"dateTime": end_iso, "timeZone": "Asia/Bangkok"},
    }
    event = service.events().insert(calendarId="primary", body=body).execute()
    print(f"สร้างแล้ว: {event.get('htmlLink')}")
    return event

ตัวอย่าง: สร้างทุกวันอาทิตย์ 20:00
create_event("สรุปสิ่งที่ต้องทำประจำสัปดาห์", "2026-12-13T20:00:00+07:00", "2026-12-13T20:30:00+07:00")
แบบไหนเหมาะกับคุณ

ถ้าเอาไปใช้ในโปรเจกต์ FastAPI / Saiyarn: ใช้โค้ดข้างบนเลย เก็บ token.json ไว้ที่ server ครั้งเดียว
ถ้าจะให้ Meta AI ในแชทนี้อ่านปฏิทินเพื่อทำสรุปประจำสัปดาห์: ไม่ต้องใช้โค้ด แค่บอกว่า เชื่อม Google Calendar ผมจะเปิดการ์ดเชื่อมต่อให้ แล้วรอบหน้าสรุปจะมีทั้ง Gmail + Calendar ให้อัตโนมัติ