from typing import List, Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud.base import CRUDBase
from app.models.offres import OffreStage
from app.schemas.offre import OffreCreate, OffreUpdate

class CRUDOffre(CRUDBase[OffreStage, OffreCreate, OffreUpdate]):
    async def get_by_entreprise(self, db: AsyncSession, entreprise_id: UUID) -> List[OffreStage]:
        result = await db.execute(
            select(OffreStage).where(OffreStage.entreprise_id == entreprise_id)
        )
        return result.scalars().all()

crud_offre = CRUDOffre(OffreStage)