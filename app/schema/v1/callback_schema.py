from pydantic import BaseModel


class WirePickSchema(BaseModel):
    message_id: str
    status: str


class NpontuSchema(BaseModel):
    message_id: str
    status: str
