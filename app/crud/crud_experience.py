from typing import Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.crud.base import CRUDBase
from app.models.experiences import Experience
from app.schemas.experience import ExperienceCreate, ExperienceUpdate

class CRUDExperience(CRUDBase[Experience, ExperienceCreate, ExperienceUpdate]):
    async def get_by_user(self, db: AsyncSession, utilisateur_id: UUID) -> list[Experience]:
        result = await db.execute(select(Experience).where(Experience.utilisateur_id == utilisateur_id))
        return result.scalars().all()

crud_experience = CRUDExperience(Experience)