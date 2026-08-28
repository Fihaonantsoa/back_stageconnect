from app.crud.base import CRUDBase
from app.models.candidatures import Candidature
from app.schemas.candidature import CandidatureCreate, CandidatureUpdate

class CRUDCandidature(CRUDBase[Candidature, CandidatureCreate, CandidatureUpdate]):
    pass

crud_candidature = CRUDCandidature(Candidature)