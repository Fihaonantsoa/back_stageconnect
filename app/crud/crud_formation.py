from typing import Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud.base import CRUDBase
from app.models.formations import Formation
from app.schemas.formation import FormationCreate, FormationUpdate

class CRUDFormation(CRUDBase[Formation, FormationCreate, FormationUpdate]):
    async def get_by_user(self, db: AsyncSession, utilisateur_id: UUID) -> list[Formation]:
        result = await db.execute(select(Formation).where(Formation.utilisateur_id == utilisateur_id))
        return result.scalars().all()

crud_formation = CRUDFormation(Formation)