from sqlalchemy import String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class AuditBase(DeclarativeBase):
    pass

class JobAuditLog(AuditBase):
    __tablename__ = "job_audit_logs"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    task_correlation_id: Mapped[str] = mapped_column(String(64), index=True)
    job_name: Mapped[str] = mapped_column(String(120))
    status: Mapped[str] = mapped_column(String(32))
