from fastapi import APIRouter
from app.api.v1.endpoints import auth, utilisateurs, entreprises, offres, candidatures, favoris, messages, notifications, admin

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentification"])
api_router.include_router(utilisateurs.router, prefix="/utilisateurs", tags=["Utilisateurs"])
api_router.include_router(entreprises.router, prefix="/entreprises", tags=["Entreprises"])
api_router.include_router(offres.router, prefix="/offres", tags=["Offres"])
api_router.include_router(candidatures.router, prefix="/candidatures", tags=["Candidatures"])
api_router.include_router(favoris.router, prefix="/favoris", tags=["Favoris"])
api_router.include_router(messages.router, prefix="/messages", tags=["Messages"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["Notifications"])
api_router.include_router(admin.router, prefix="/admin", tags=["Administration"])