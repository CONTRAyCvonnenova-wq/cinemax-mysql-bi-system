from pydantic import BaseModel, Field
from typing import Literal

class TicketCreate(BaseModel):
    ticket_id: str = Field(..., examples=["B05"])
    showtime_id: str = Field(..., examples=["F01"])
    customer_id: str = Field(..., examples=["C01"])
    seat: str = Field(..., examples=["A02"])
    status: Literal["Vendido", "Reservado", "Cancelado"] = "Vendido"
