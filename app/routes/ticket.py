import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_async_db
from app.curd.ticket import ticket_crud, ticket_reply_crud
from app.schema.ticket import TicketCreate, TicketOut, TicketUpdateStatus, ReplyCreate, ReplyOut
from app.permissions.ticket import check_ticket_access
from app.services.current_user import get_current_user, require_super_admin

router = APIRouter(prefix="/tickets", tags=["Tickets"])


@router.post("/", response_model=TicketOut, status_code=201)
async def create_ticket(
    data: TicketCreate,
    db: AsyncSession = Depends(get_async_db),
    current_user=Depends(get_current_user),
):
    return await ticket_crud.create_ticket(db, current_user.id, data)


@router.get("/", response_model=list[TicketOut])
async def my_tickets(
    db: AsyncSession = Depends(get_async_db),
    current_user=Depends(get_current_user),
):
    return await ticket_crud.list_for_customer(db, current_user.id)


@router.get("/{ticket_id}", response_model=TicketOut)
async def get_ticket(
    ticket_id: uuid.UUID,
    db: AsyncSession = Depends(get_async_db),
    current_user=Depends(get_current_user),
):
    ticket = await ticket_crud.get_or_404(db, id=ticket_id, load_relationships=["replies"])
    check_ticket_access(ticket, current_user)
    return ticket


@router.post("/{ticket_id}/replies", response_model=ReplyOut, status_code=201)
async def reply_to_ticket(
    ticket_id: uuid.UUID,
    data: ReplyCreate,
    db: AsyncSession = Depends(get_async_db),
    current_user=Depends(get_current_user),
):
    ticket = await ticket_crud.get_or_404(db, id=ticket_id)
    check_ticket_access(ticket, current_user)
    return await ticket_reply_crud.add_reply(db, ticket_id, current_user.id, data)


# --- Super admin only ---

@router.get("/admin/all", response_model=list[TicketOut])
async def admin_list_tickets(
    status: str | None = None,
    db: AsyncSession = Depends(get_async_db),
    current_user=Depends(require_super_admin),
):
    return await ticket_crud.list_all(db, status)


@router.patch("/admin/{ticket_id}/status", response_model=TicketOut)
async def admin_update_status(
    ticket_id: uuid.UUID,
    data: TicketUpdateStatus,
    db: AsyncSession = Depends(get_async_db),
    current_user=Depends(require_super_admin),
):
    ticket = await ticket_crud.get_or_404(db, id=ticket_id)
    return await ticket_crud.update_status(db, ticket, data)
