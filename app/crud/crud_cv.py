from typing import Optional
from uuid import UUID
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud.base import CRUDBase
from app.models.cvs import CV
from app.schemas.cv import CVCreate, CVUpdate

class CRUDCV(CRUDBase[CV, CVCreate, CVUpdate]):
    async def get_by_user(self, db: AsyncSession, utilisateur_id: UUID) -> list[CV]:
        result = await db.execute(select(CV).where(CV.utilisateur_id == utilisateur_id))
        return result.scalars().all()

    async def get_principal(self, db: AsyncSession, utilisateur_id: UUID) -> Optional[CV]:
        result = await db.execute(
            select(CV).where(
                and_(CV.utilisateur_id == utilisateur_id, CV.est_principal == True)
            )
        )
        return result.scalar_one_or_none()

    async def set_principal(self, db: AsyncSession, cv_id: UUID, utilisateur_id: UUID) -> None:
        """Définit un CV comme principal, désactive les autres."""
        # Désactiver l'ancien principal
        old_principal = await self.get_principal(db, utilisateur_id)
        if old_principal and old_principal.id != cv_id:
            old_principal.est_principal = False
            db.add(old_principal)
        
        # Activer le nouveau
        cv = await self.get(db, id=cv_id)
        if cv:
            cv.est_principal = True
            db.add(cv)
        
        await db.commit()

crud_cv = CRUDCV(CV)