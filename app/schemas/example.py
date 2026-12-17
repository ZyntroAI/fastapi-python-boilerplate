from pydantic import BaseModel


class ExampleCreate(BaseModel):
    name: str


class ExampleRead(BaseModel):
    id: int
    name: str

    model_config = {"from_attributes": True}
