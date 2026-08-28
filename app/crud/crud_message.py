from app.crud.base import CRUDBase
from app.models.messages import Message
from app.schemas.message import MessageCreate, MessageUpdate

class CRUDMessage(CRUDBase[Message, MessageCreate, MessageUpdate]):
    pass

crud_message = CRUDMessage(Message)