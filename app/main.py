import logging
from datetime import datetime, timezone
from fastapi import FastAPI, Depends, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.api.v1.router import api_router
from fastapi import Request
import time

from app.core.database import get_db
from app.core.config import settings
from app.core.exceptions import AppException

# Configuration des logs
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ----------------------------
# 1. Création de l'application
# ----------------------------
app = FastAPI(
    title="Plateforme de Recherche de Stage API",
    version="1.0.0",
    description=(
        "API pour la plateforme de recherche de stage – "
        "candidats, entreprises, offres, candidatures, entretiens, messages, notifications."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# ----------------------------
# 2. Middleware CORS
# ----------------------------
origins = [
    "http://localhost:3000",   # Frontend React / Vue en développement
    "http://localhost:8000",
    "http://127.0.0.1:8000",
    # Ajoutez vos domaines de production ici
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    print(f"{request.method} {request.url.path} - {response.status_code} - {process_time:.3f}s")
    return response

# Intégration des routeurs
app.include_router(api_router, prefix="/api/v1")

# ----------------------------
# 3. Gestionnaires d'exceptions globaux
# ----------------------------
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Gère les erreurs HTTP levées par FastAPI ou par nous-mêmes."""
    logger.error(f"HTTP {exc.status_code} – {exc.detail} (path: {request.url.path})")
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail, "status_code": exc.status_code},
    )

@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    """Gère les exceptions métier personnalisées."""
    logger.error(f"AppException {exc.status_code} – {exc.message} (path: {request.url.path})")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.message,
            "status_code": exc.status_code,
            "details": exc.details,
        },
    )

# ----------------------------
# 4. Endpoints de base
# ----------------------------
@app.get("/", tags=["Root"])
async def root():
    """Message de bienvenue."""
    return {
        "message": "Bienvenue sur l'API de la plateforme de stage",
        "version": app.version,
        "documentation": "/docs",
        "health": "/health",
    }

@app.get("/health", tags=["Health"])
async def health_check(db: AsyncSession = Depends(get_db)):
    """
    Vérifie l'état de l'API et la connexion à la base de données.
    """
    db_status = "unknown"
    try:
        # Exécute une requête simple pour valider la connexion
        result = await db.execute(text("SELECT 1"))
        db_status = "connected" if result.scalar() == 1 else "error"
    except Exception as e:
        logger.error(f"Health check database error: {e}")
        db_status = f"error: {str(e)}"

    return {
        "status": "ok",
        "database": db_status,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

# ----------------------------
# 5. Intégration des routeurs (plus tard)
# ----------------------------
# from app.api.v1.router import api_router
# app.include_router(api_router, prefix="/api/v1")

# Vous pouvez ajouter un endpoint de test pour vérifier que tout fonctionne
@app.get("/test", tags=["Test"])
async def test_endpoint():
    return {"message": "L'API répond correctement !"}

# ----------------------------
# 6. Gestion des événements (démarrage / arrêt)
# ----------------------------
@app.on_event("startup")
async def startup_event():
    logger.info("Démarrage de l'API – Plateforme de stage")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Arrêt de l'API – Plateforme de stage")