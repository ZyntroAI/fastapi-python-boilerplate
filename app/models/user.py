from sqlalchemy import String, Boolean, DateTime, Text, JSON, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from app.core.database import Base

Keep your existing User class — add these fields inside:
class User(Base):
tablename = "users"

id: Mapped[int] = mapped_column(primary_key=True, index=True)
email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
username: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
hashed_password: Mapped[str | None] = mapped_column(String(255), nullable=True) # Allow social-only users
is_active: Mapped[bool] = mapped_column(Boolean, default=True)
is_superuser: Mapped[bool] = mapped_column(Boolean, default=False)

reset_token: Mapped[str | None] = mapped_column(String(255), nullable=True)
reset_token_expires: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

# Social auth
google_id: Mapped[str | None] = mapped_column(String(255), unique=True, nullable=True)
github_id: Mapped[str | None] = mapped_column(String(255), unique=True, nullable=True)
avatar_url: Mapped[str | None] = mapped_column(String(500), nullable=True)

created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

--------------------------
Social Account Model
app/models/social_account.py
--------------------------
class SocialAccount(Base):
tablename = "social_accounts"

id: Mapped[int] = mapped_column(primary_key=True)
user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
provider: Mapped[str] = mapped_column(String(50), nullable=False) # "google" / "github"
social_id: Mapped[str] = mapped_column(String(255), nullable=False)
access_token: Mapped[str | None] = mapped_column(Text, nullable=True)
refresh_token: Mapped[str | None] = mapped_column(Text, nullable=True)
expires_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

user = relationship("User", backref="social_accounts")

--------------------------
Audit Log Model
app/models/audit_log.py
--------------------------
class AuditLog(Base):
tablename = "audit_logs"

id: Mapped[int] = mapped_column(primary_key=True)
user_id: Mapped[int | None] = mapped_column(Integer, index=True, nullable=True)
action: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
resource_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
resource_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
ip_address: Mapped[str | None] = mapped_column(String(45), nullable=True)
user_agent: Mapped[str | None] = mapped_column(Text, nullable=True)
request_data: Mapped[dict | None] = mapped_column(JSON, nullable=True)
response_status: Mapped[int | None] = mapped_column(Integer, nullable=True)
error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
