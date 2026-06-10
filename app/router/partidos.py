from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from database import get_db

router = APIRouter(
    prefix="/partidos",
    tags=["Partidos"]
)


@router.get("/")
def obtener_partidos(db: Session = Depends(get_db)):
    query = text("""
                 
        SELECT
            id AS partido_id,
            equipo_local,
            equipo_visitante,
            fecha_partido
        FROM partido
        WHERE activo = true
        ORDER BY fecha_partido;
    """)

    result = db.execute(query)

    partidos = []
    for row in result:
        partidos.append({
            "partido_id": row.partido_id,
            "equipo_local": row.equipo_local,
            "equipo_visitante": row.equipo_visitante,
            "fecha_partido": str(row.fecha_partido)
        })

    return partidos


@router.get("/{partido_id}")
def obtener_partido_por_id(partido_id: int, db: Session = Depends(get_db)):
    query = text("""
        SELECT
            id AS partido_id,
            equipo_local,
            equipo_visitante,
            fecha_partido
        FROM partido
        WHERE id = :partido_id
        GROUP BY
            partido_id,
            equipo_local,
            equipo_visitante,
            fecha_partido
    """)

    result = db.execute(query, {"partido_id": partido_id})
    row = result.fetchone()

    if row is None:
        return {
            "mensaje": "Partido no encontrado"
        }

    return {
        "partido_id": row.partido_id,
        "equipo_local": row.equipo_local,
        "equipo_visitante": row.equipo_visitante,
        "fecha_partido": str(row.fecha_partido)
    }