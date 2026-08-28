from typing import Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud.base import CRUDBase
from app.models.utilisateur_competences import UtilisateurCompetence
from app.schemas.competence import UtilisateurCompetenceCreate, UtilisateurCompetenceUpdate

class CRUDUtilisateurCompetence(CRUDBase[UtilisateurCompetence, UtilisateurCompetenceCreate, UtilisateurCompetenceUpdate]):
    async def get_by_user(self, db: AsyncSession, utilisateur_id: UUID) -> list[UtilisateurCompetence]:
        result = await db.execute(
            select(UtilisateurCompetence).where(UtilisateurCompetence.utilisateur_id == utilisateur_id)
        )
        return result.scalars().all()

    async def get_by_user_and_competence(
        self, db: AsyncSession, utilisateur_id: UUID, competence_id: UUID
    ) -> Optional[UtilisateurCompetence]:
        result = await db.execute(
            select(UtilisateurCompetence).where(
                UtilisateurCompetence.utilisateur_id == utilisateur_id,
                UtilisateurCompetence.competence_id == competence_id
            )
        )
        return result.scalar_one_or_none()

    async def remove_by_user_and_competence(
        self, db: AsyncSession, utilisateur_id: UUID, competence_id: UUID
    ) -> bool:
        uc = await self.get_by_user_and_competence(db, utilisateur_id, competence_id)
        if uc:
            await db.delete(uc)
            await db.commit()
            return True
        return False

crud_utilisateur_competence = CRUDUtilisateurCompetence(UtilisateurCompetence)