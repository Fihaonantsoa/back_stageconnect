from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud.base import CRUDBase
from app.models.utilisateurs import Utilisateur
from app.schemas.utilisateur import UtilisateurCreate, UtilisateurUpdate

class CRUDUtilisateur(CRUDBase[Utilisateur, UtilisateurCreate, UtilisateurUpdate]):
    async def get_by_email(self, db: AsyncSession, email: str) -> Optional[Utilisateur]:
        result = await db.execute(select(Utilisateur).where(Utilisateur.email == email))
        return result.scalar_one_or_none()

    async def create(self, db: AsyncSession, *, obj_in: UtilisateurCreate) -> Utilisateur:
        # Ici on pourrait hacher le mot de passe avant la création
        # mais on le fera dans le service/auth
        return await super().create(db, obj_in=obj_in)

crud_utilisateur = CRUDUtilisateur(Utilisateur)