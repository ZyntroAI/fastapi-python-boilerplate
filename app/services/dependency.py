# ตัวอย่างการจัดการ DB session ที่ดีกว่า
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

async def get_db() -> AsyncSession: # ✅ ใช้ async generator
    async with async_session_maker() as session:
        yield session # FastAPI จะจัดการปิด session ให้เองหลังจบ request

# ใน router
@router.get("/posts/{post_id}")
async def get_post(
    post_id: UUID4,
    db: AsyncSession = Depends(get_db), # ✅ ใช้ session จาก dependency
    token_data: dict = Depends(parse_jwt),
):
    ...