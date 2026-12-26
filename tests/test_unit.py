"""Unit tests: check the app's rules directly, without sending requests."""
import sqlite3

import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from app.schemas import TicketCreate
from app.tickets import find_ticket

DETAILS = {"customer_name": "Juan", "device": "Phone", "problem": "Broken screen"}


def test_new_ticket_is_pending_by_default():
    assert TicketCreate(**DETAILS).status.value == "pending"


def test_extra_spaces_are_removed():
    ticket = TicketCreate(**{**DETAILS, "device": "  Laptop  "})
    assert ticket.device == "Laptop"


def test_blank_name_is_rejected():
    with pytest.raises(ValidationError):
        TicketCreate(**{**DETAILS, "customer_name": "   "})


def test_unknown_status_is_rejected():
    with pytest.raises(ValidationError):
        TicketCreate(**DETAILS, status="lost")


def test_find_ticket_raises_404_when_missing():
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.execute("CREATE TABLE tickets (id INTEGER PRIMARY KEY)")
    with pytest.raises(HTTPException) as error:
        find_ticket(db, 1)
    assert error.value.status_code == 404
    db.close()
