from sqlalchemy import ForeignKey
from sqlalchemy.orm import relationship

class User(Base):
    __tablename__ = "users"

    id = Column(primary_key=True)

    role_id = Column(
        ForeignKey("roles.id"),
        nullable=False
    )

    role = relationship(
        "Role",
        lazy="joined"
    )