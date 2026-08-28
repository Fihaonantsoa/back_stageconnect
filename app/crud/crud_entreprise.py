from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud.base import CRUDBase
from app.models.entreprises import Entreprise
from app.schemas.entreprise import EntrepriseCreate, EntrepriseUpdate

class CRUDEntreprise(CRUDBase[Entreprise, EntrepriseCreate, EntrepriseUpdate]):
    async def get_by_email(self, db: AsyncSession, email: str) -> Optional[Entreprise]:
        result = await db.execute(select(Entreprise).where(Entreprise.email == email))
        return result.scalar_one_or_none()

crud_entreprise = CRUDEntreprise(Entreprise)