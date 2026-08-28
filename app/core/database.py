from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings

# Moteur asynchrone
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=True,          # Affiche les requêtes SQL dans la console (utile en dev)
    future=True,
    pool_size=20,       # Nombre de connexions maintenues dans le pool
    max_overflow=10,
)

# Fabrique de sessions asynchrones
AsyncSessionLocal = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

# Base pour les modèles SQLAlchemy (OR)
Base = declarative_base()

# Dépendance FastAPI pour injecter la session dans les routes
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session