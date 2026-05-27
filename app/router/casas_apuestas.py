from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from database import get_db

router = APIRouter(
    prefix="/casas-apuestas",
    tags=["Casas de Apuestas"]
)


@router.get("/")
def obtener_casas_apuestas(db: Session = Depends(get_db)):
    query = text("""
        SELECT
            casa_apuesta,
            COUNT(DISTINCT partido_id) AS total_partidos,
            COUNT(DISTINCT mercado) AS total_mercados,
            COUNT(*) AS total_cuotas
        FROM vw_mejores_cuotas
        GROUP BY casa_apuesta
        ORDER BY casa_apuesta ASC
    """)

    result = db.execute(query)

    casas = []
    for row in result:
        casas.append({
            "casa_apuesta": row.casa_apuesta,
            "total_partidos": row.total_partidos,
            "total_mercados": row.total_mercados,
            "total_cuotas": row.total_cuotas
        })

    return casas


@router.get("/partido/{partido_id}")
def obtener_casas_por_partido(
    partido_id: int,
    db: Session = Depends(get_db)
):
    query = text("""
        SELECT
            casa_apuesta,
            COUNT(DISTINCT mercado) AS total_mercados,
            COUNT(*) AS total_cuotas
        FROM vw_mejores_cuotas
        WHERE partido_id = :partido_id
        GROUP BY casa_apuesta
        ORDER BY casa_apuesta ASC
    """)

    result = db.execute(query, {"partido_id": partido_id})

    casas = []
    for row in result:
        casas.append({
            "casa_apuesta": row.casa_apuesta,
            "total_mercados": row.total_mercados,
            "total_cuotas": row.total_cuotas
        })

    return casas


@router.get("/partido/{partido_id}/mercado/{mercado}")
def obtener_casas_por_partido_y_mercado(
    partido_id: int,
    mercado: str,
    db: Session = Depends(get_db)
):
    query = text("""
        SELECT
            casa_apuesta,
            COUNT(*) AS total_cuotas
        FROM vw_mejores_cuotas
        WHERE partido_id = :partido_id
          AND mercado = :mercado
        GROUP BY casa_apuesta
        ORDER BY casa_apuesta ASC
    """)

    result = db.execute(query, {
        "partido_id": partido_id,
        "mercado": mercado
    })

    casas = []
    for row in result:
        casas.append({
            "casa_apuesta": row.casa_apuesta,
            "total_cuotas": row.total_cuotas
        })

    return casas


@router.get("/{casa_apuesta}")
def obtener_casa_apuesta_por_nombre(
    casa_apuesta: str,
    db: Session = Depends(get_db)
):
    query = text("""
        SELECT
            casa_apuesta,
            COUNT(DISTINCT partido_id) AS total_partidos,
            COUNT(DISTINCT mercado) AS total_mercados,
            COUNT(*) AS total_cuotas
        FROM vw_mejores_cuotas
        WHERE casa_apuesta = :casa_apuesta
        GROUP BY casa_apuesta
    """)

    result = db.execute(query, {"casa_apuesta": casa_apuesta})
    row = result.fetchone()

    if row is None:
        return {
            "mensaje": "Casa de apuesta no encontrada"
        }

    return {
        "casa_apuesta": row.casa_apuesta,
        "total_partidos": row.total_partidos,
        "total_mercados": row.total_mercados,
        "total_cuotas": row.total_cuotas
    }