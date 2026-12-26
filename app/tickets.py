"""The five ticket endpoints (Create, Read, Update, Delete)."""
import sqlite3

from fastapi import APIRouter, Depends, HTTPException, Path

from .database import get_db
from .schemas import Error, Message, Ticket, TicketCreate, TicketUpdate

router = APIRouter(prefix="/api/v1/tickets", tags=["Tickets"])

# Error responses shown in Swagger, with a sample message for each
def error_doc(code: int, description: str, message: str) -> dict:
    example = {"application/json": {"example": {"error": message}}}
    return {code: {"model": Error, "description": description, "content": example}}


BAD_BODY = error_doc(400, "Invalid input", "customer_name: Field required")
BAD_ID = error_doc(400, "Invalid id",
                   "ticket_id: Input should be a valid integer, unable to parse string as an integer")
NOT_FOUND = error_doc(404, "Ticket not found", "Ticket not found")
TicketId = Path(ge=1, le=2**63 - 1, description="The ticket's id")


def find_ticket(db: sqlite3.Connection, ticket_id: int) -> dict:
    """Return one ticket, or stop with a 404 error."""
    row = db.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return dict(row)


@router.post("", status_code=201, response_model=Ticket, responses=BAD_BODY,
             summary="Create a ticket")
def create_ticket(ticket: TicketCreate, db=Depends(get_db)):
    cursor = db.execute(
        "INSERT INTO tickets (customer_name, device, problem, status) VALUES (?, ?, ?, ?)",
        (ticket.customer_name, ticket.device, ticket.problem, ticket.status.value),
    )
    db.commit()  # save before replying
    return find_ticket(db, cursor.lastrowid)


@router.get("", response_model=list[Ticket], summary="List all tickets")
def list_tickets(db=Depends(get_db)):
    return [dict(row) for row in db.execute("SELECT * FROM tickets ORDER BY id")]


@router.get("/{ticket_id}", response_model=Ticket,
            responses={**BAD_ID, **NOT_FOUND}, summary="View one ticket")
def get_ticket(ticket_id: int = TicketId, db=Depends(get_db)):
    return find_ticket(db, ticket_id)


@router.put("/{ticket_id}", response_model=Ticket,
            responses={**BAD_BODY, **NOT_FOUND}, summary="Update a ticket")
def update_ticket(ticket: TicketUpdate, ticket_id: int = TicketId, db=Depends(get_db)):
    find_ticket(db, ticket_id)  # 404 if it does not exist
    db.execute(
        "UPDATE tickets SET customer_name = ?, device = ?, problem = ?, status = ? WHERE id = ?",
        (ticket.customer_name, ticket.device, ticket.problem, ticket.status.value, ticket_id),
    )
    db.commit()
    return find_ticket(db, ticket_id)


@router.delete("/{ticket_id}", response_model=Message,
               responses={**BAD_ID, **NOT_FOUND}, summary="Delete a ticket")
def delete_ticket(ticket_id: int = TicketId, db=Depends(get_db)):
    find_ticket(db, ticket_id)
    db.execute("DELETE FROM tickets WHERE id = ?", (ticket_id,))
    db.commit()
    return {"message": "Ticket deleted"}
