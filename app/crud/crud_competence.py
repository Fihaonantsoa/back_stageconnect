from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud.base import CRUDBase
from app.models.competences import Competence
from app.schemas.competence import CompetenceCreate, CompetenceUpdate

class CRUDCompetence(CRUDBase[Competence, CompetenceCreate, CompetenceUpdate]):
    async def get_by_nom(self, db: AsyncSession, nom: str) -> Optional[Competence]:
        result = await db.execute(select(Competence).where(Competence.nom == nom))
        return result.scalar_one_or_none()

crud_competence = CRUDCompetence(Competence)