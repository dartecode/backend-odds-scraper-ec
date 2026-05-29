from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from database import get_db
from app.router import cuotas, partidos, mercados, casas_apuestas, comparador
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Odds Backend",
    description="Backend para comparador de cuotas con Supabase",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://frontend-odds-scraper-ec.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(cuotas.router)
app.include_router(partidos.router)
app.include_router(mercados.router)
app.include_router(casas_apuestas.router)
app.include_router(comparador.router)


@app.get("/")
def inicio():
    return {
        "mensaje": "Backend funcionando correctamente"
    }


@app.get("/health")
def health():
    return {
        "status": "ok"
    }


@app.get("/test-db")
def test_db(db: Session = Depends(get_db)):
    result = db.execute(text("SELECT NOW()"))
    fecha = result.scalar()

    return {
        "conexion": "ok",
        "fecha_servidor": str(fecha)
    }