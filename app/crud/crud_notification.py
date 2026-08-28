from app.crud.base import CRUDBase
from app.models.notifications import Notification
from app.schemas.notification import NotificationCreate, NotificationUpdate

class CRUDNotification(CRUDBase[Notification, NotificationCreate, NotificationUpdate]):
    pass

crud_notification = CRUDNotification(Notification)