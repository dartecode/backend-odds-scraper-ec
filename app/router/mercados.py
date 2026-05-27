from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from database import get_db

router = APIRouter(
    prefix="/mercados",
    tags=["Mercados"]
)


@router.get("/")
def obtener_mercados(db: Session = Depends(get_db)):
    query = text("""
        SELECT
            mercado,
            mercado_nombre,
            COUNT(DISTINCT partido_id) AS total_partidos,
            COUNT(*) AS total_cuotas
        FROM vw_mejores_cuotas
        GROUP BY
            mercado,
            mercado_nombre
        ORDER BY mercado_nombre ASC
    """)

    result = db.execute(query)

    mercados = []
    for row in result:
        mercados.append({
            "mercado": row.mercado,
            "mercado_nombre": row.mercado_nombre,
            "total_partidos": row.total_partidos,
            "total_cuotas": row.total_cuotas
        })

    return mercados


@router.get("/partido/{partido_id}")
def obtener_mercados_por_partido(
    partido_id: int,
    db: Session = Depends(get_db)
):
    query = text("""
        SELECT
            mercado,
            mercado_nombre,
            COUNT(*) AS total_cuotas
        FROM vw_mejores_cuotas
        WHERE partido_id = :partido_id
        GROUP BY
            mercado,
            mercado_nombre
        ORDER BY mercado_nombre ASC
    """)

    result = db.execute(query, {"partido_id": partido_id})

    mercados = []
    for row in result:
        mercados.append({
            "mercado": row.mercado,
            "mercado_nombre": row.mercado_nombre,
            "total_cuotas": row.total_cuotas
        })

    return mercados


@router.get("/{mercado}")
def obtener_mercado_por_codigo(
    mercado: str,
    db: Session = Depends(get_db)
):
    query = text("""
        SELECT
            mercado,
            mercado_nombre,
            COUNT(DISTINCT partido_id) AS total_partidos,
            COUNT(*) AS total_cuotas
        FROM vw_mejores_cuotas
        WHERE mercado = :mercado
        GROUP BY
            mercado,
            mercado_nombre
    """)

    result = db.execute(query, {"mercado": mercado})
    row = result.fetchone()

    if row is None:
        return {
            "mensaje": "Mercado no encontrado"
        }

    return {
        "mercado": row.mercado,
        "mercado_nombre": row.mercado_nombre,
        "total_partidos": row.total_partidos,
        "total_cuotas": row.total_cuotas
    }