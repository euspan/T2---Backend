from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.database import engine, Base
from app.routers import produtos


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="API de Gerenciamento de Produtos",
    description="API REST completa com CRUD usando FastAPI e PostgreSQL",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(produtos.router, prefix="/produtos", tags=["Produtos"])


@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "message": "API de Gerenciamento de Produtos"}


@app.get("/health", tags=["Health"])
def health():
    return {"status": "healthy"}
