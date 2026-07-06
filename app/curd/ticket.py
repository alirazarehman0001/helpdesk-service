from typing import Optional
import uuid

from app.common.async_create import AsyncCreateMethodBase
from app.common.async_get import AsyncGetMethodBase
from app.common.async_update import AsyncUpdateMethodBase
from app.models.ticket import Ticket, TicketReply
from app.schema.ticket import TicketCreate, TicketUpdateStatus, ReplyCreate


class TicketCRUD(
    AsyncGetMethodBase[Ticket, TicketCreate, TicketUpdateStatus],
    AsyncCreateMethodBase[Ticket, TicketCreate, TicketUpdateStatus],
    AsyncUpdateMethodBase[Ticket, TicketCreate, TicketUpdateStatus],
):
    async def create_ticket(self, db, customer_id: uuid.UUID, obj_in: TicketCreate) -> Ticket:
        data = obj_in.model_dump(exclude_unset=True)
        data["customer_id"] = customer_id
        return await self.create(db, data)

    async def list_for_customer(self, db, customer_id: uuid.UUID, skip=0, limit=100):
        return await self.get_multi(
            db, customer_id=customer_id, order_by=Ticket.created_at.desc(), skip=skip, limit=limit
        )

    async def list_all(self, db, status: Optional[str] = None, skip=0, limit=100):
        filters = {"status": status} if status else {}
        return await self.get_multi(db, order_by=Ticket.created_at.desc(), skip=skip, limit=limit, **filters)

    async def update_status(self, db, ticket: Ticket, obj_in: TicketUpdateStatus) -> Ticket:
        return await self.update(db, ticket, obj_in)


class TicketReplyCRUD(
    AsyncGetMethodBase[TicketReply, ReplyCreate, ReplyCreate],
    AsyncCreateMethodBase[TicketReply, ReplyCreate, ReplyCreate],
):
    async def add_reply(self, db, ticket_id: uuid.UUID, sender_id: uuid.UUID, obj_in: ReplyCreate) -> TicketReply:
        data = obj_in.model_dump(exclude_unset=True)
        data["ticket_id"] = ticket_id
        data["sender_id"] = sender_id
        return await self.create(db, data)


ticket_crud = TicketCRUD(Ticket)
ticket_reply_crud = TicketReplyCRUD(TicketReply)
