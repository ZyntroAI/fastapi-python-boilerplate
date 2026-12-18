from sqlmodel import Field, SQLModel


class TaskBase(SQLModel):
    title: str = Field(min_length=1, max_length=120, index=True)
    completed: bool = Field(default=False)


class Task(TaskBase, table=T[span_18](start_span)[span_18](end_span)[span_20](start_span)[span_20](end_span)rue):
    id: int | None = Field(default=None, primary_key=True)
    owner_username: str = Field(index=True)


class TaskCreate(TaskBase):
    pass


class TaskPublic(TaskBase):
    id: int
