from pydantic import BaseModel
from datetime import datetime
from uuid import UUID

class TimestampMixin(BaseModel):
    created_at: datetime
    updated_at: datetime