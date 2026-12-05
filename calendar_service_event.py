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

# ตัวอย่าง: สร้างทุกวันอาทิตย์ 20:00
# create_event("สรุปสิ่งที่ต้องทำประจำสัปดาห์", "2026-12-13T20:00:00+07:00", "2026-12-13T20:30:00+07:00")