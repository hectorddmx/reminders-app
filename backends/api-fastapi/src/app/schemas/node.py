from datetime import date, datetime, time
from uuid import UUID

from pydantic import BaseModel


class NodeBase(BaseModel):
    title: str
    description: str | None = None
    node_type: str  # 'root', 'date', 'reminder'
    scheduled_date: date | None = None
    scheduled_time: time | None = None


class NodeCreate(NodeBase):
    parent_id: UUID | None = None


class NodeUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    scheduled_date: date | None = None
    scheduled_time: time | None = None
    is_completed: bool | None = None


class NodeResponse(NodeBase):
    id: UUID
    parent_id: UUID | None
    is_completed: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class NodeTreeResponse(NodeResponse):
    children: list["NodeTreeResponse"] = []

    class Config:
        from_attributes = True
