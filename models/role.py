from sqlalchemy import String, Table, Column, ForeignKey
from sqlalchemy.orm import relationship

from app.db.base import Base

role_permissions = Table(
    "role_permissions",
    Base.metadata,
    Column(
        "role_id",
        ForeignKey("roles.id"),
        primary_key=True
    ),
    Column(
        "permission_id",
        ForeignKey("permissions.id"),
        primary_key=True
    ),
)


class Role(Base):
    __tablename__ = "roles"

    id = Column(primary_key=True)
    name = Column(String(50), unique=True)

    permissions = relationship(
        "Permission",
        secondary=role_permissions,
        lazy="joined"
    )