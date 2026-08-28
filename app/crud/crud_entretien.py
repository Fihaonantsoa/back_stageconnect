from app.crud.base import CRUDBase
from app.models.entretiens import Entretien
from app.schemas.entretien import EntretienCreate, EntretienUpdate

class CRUDEntretien(CRUDBase[Entretien, EntretienCreate, EntretienUpdate]):
    pass

crud_entretien = CRUDEntretien(Entretien)