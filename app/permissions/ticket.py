from app.exceptions import APIException
from app.models.ticket import Ticket
from app.models.user import User, UserRole


def check_ticket_access(ticket: Ticket, current_user: User) -> None:
    if current_user.role != UserRole.SUPER_ADMIN and ticket.customer_id != current_user.id:
        raise APIException(status_code=403, error_code="FORBIDDEN", message="Not allowed to access this ticket")
