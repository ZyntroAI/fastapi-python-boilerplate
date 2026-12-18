from sqlmodel import Field, SQLModel


class TaskBase(SQLModel):
    title: str = Field(min_length=1, max_length=120, index=True)
    completed: bool = Field(default=False)


class Task(TaskBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    owner_username: str = Field(index=True)


class TaskCreate(TaskBase):
    pass


class TaskPublic(TaskBase):
    id: int
