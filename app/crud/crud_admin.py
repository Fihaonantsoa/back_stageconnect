from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud.base import CRUDBase
from app.models.admins import Admin
from app.schemas.admin import AdminCreate, AdminUpdate

class CRUDAdmin(CRUDBase[Admin, AdminCreate, AdminUpdate]):
    async def get_by_email(self, db: AsyncSession, email: str) -> Optional[Admin]:
        result = await db.execute(select(Admin).where(Admin.email == email))
        return result.scalar_one_or_none()

crud_admin = CRUDAdmin(Admin)