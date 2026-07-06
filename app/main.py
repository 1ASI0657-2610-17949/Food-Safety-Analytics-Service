from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.core.database import engine, Base
from app.controllers import safety_controller

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize DB Tables
    async with engine.begin() as conn:
        # In a real production app, use Alembic migrations instead of create_all
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Cleanup DB connection on shutdown
    await engine.dispose()

app = FastAPI(
    title="Food Safety Analytics Service",
    description="Microservicio de Alimenta para evaluación de alimentos excedentes utilizando IA.",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(safety_controller.router)

@app.get("/health")
def health_check():
    return {"status": "ok"}
