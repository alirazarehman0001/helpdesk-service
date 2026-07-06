import uuid
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel

from app.models.ticket import TicketStatus, TicketPriority


class TicketCreate(BaseModel):
    subject: str
    description: str
    priority: TicketPriority = TicketPriority.MEDIUM


class TicketUpdateStatus(BaseModel):
    status: Optional[TicketStatus] = None
    assigned_to: Optional[uuid.UUID] = None


class ReplyCreate(BaseModel):
    message: str


class ReplyOut(BaseModel):
    id: uuid.UUID
    sender_id: uuid.UUID
    message: str
    created_at: datetime

    class Config:
        from_attributes = True


class TicketOut(BaseModel):
    id: uuid.UUID
    subject: str
    description: str
    status: TicketStatus
    priority: TicketPriority
    customer_id: uuid.UUID
    assigned_to: Optional[uuid.UUID]
    created_at: datetime
    replies: List[ReplyOut] = []

    class Config:
        from_attributes = True
