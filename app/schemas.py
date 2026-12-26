"""The shape of the data the API accepts and returns."""
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class Status(str, Enum):
    pending = "pending"
    in_progress = "in_progress"
    done = "done"


class TicketCreate(BaseModel):
    """What the client sends to create a ticket."""
    model_config = ConfigDict(str_strip_whitespace=True)  # "   " counts as empty

    customer_name: str = Field(min_length=1, examples=["Juan Dela Cruz"])
    device: str = Field(min_length=1, examples=["Android phone"])
    problem: str = Field(min_length=1, examples=["Broken screen"])
    status: Status = Status.pending


class TicketUpdate(TicketCreate):
    """PUT replaces the whole ticket, so status is required too."""
    status: Status


class Ticket(TicketCreate):
    """What the API sends back."""
    id: int
    created_at: str = Field(description="UTC date and time")


class Error(BaseModel):
    error: str


class Message(BaseModel):
    message: str
