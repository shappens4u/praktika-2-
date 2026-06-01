from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class AppointmentCreate(BaseModel):
    consultant_id: int
    service_id: int
    date_time_start: datetime
    comment: Optional[str] = None

class AppointmentResponse(BaseModel):
    id: int
    client_id: int
    consultant_id: int
    service_id: int
    date_time_start: datetime
    date_time_end: datetime
    status: str
    comment: Optional[str]

    class Config:
        from_attributes = True