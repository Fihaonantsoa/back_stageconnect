from app.crud.base import CRUDBase
from app.models.favoris import Favori
from app.schemas.favori import FavoriCreate, FavoriUpdate

class CRUDFavori(CRUDBase[Favori, FavoriCreate, FavoriUpdate]):
    pass

crud_favori = CRUDFavori(Favori)