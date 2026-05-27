from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from database import get_db

router = APIRouter(
    prefix="/cuotas",
    tags=["Cuotas"]
)


@router.get("/")
def obtener_cuotas(db: Session = Depends(get_db)):
    query = text("""
        SELECT
            partido_id,
            equipo_local,
            equipo_visitante,
            fecha_partido,
            mercado,
            mercado_nombre,
            seleccion,
            seleccion_nombre,
            linea,
            cuota,
            casa_apuesta,
            fecha_captura
        FROM vw_mejores_cuotas
        ORDER BY fecha_partido ASC, mercado ASC, seleccion ASC, cuota DESC
    """)

    result = db.execute(query)

    cuotas = []
    for row in result:
        cuotas.append({
            "partido_id": row.partido_id,
            "equipo_local": row.equipo_local,
            "equipo_visitante": row.equipo_visitante,
            "fecha_partido": str(row.fecha_partido),
            "mercado": row.mercado,
            "mercado_nombre": row.mercado_nombre,
            "seleccion": row.seleccion,
            "seleccion_nombre": row.seleccion_nombre,
            "linea": row.linea,
            "cuota": float(row.cuota),
            "casa_apuesta": row.casa_apuesta,
            "fecha_captura": str(row.fecha_captura)
        })

    return cuotas


@router.get("/mejores")
def mejores_cuotas(db: Session = Depends(get_db)):
    query = text("""
        SELECT DISTINCT ON (partido_id, mercado, seleccion)
            partido_id,
            equipo_local,
            equipo_visitante,
            fecha_partido,
            mercado,
            mercado_nombre,
            seleccion,
            seleccion_nombre,
            linea,
            cuota,
            casa_apuesta,
            fecha_captura
        FROM vw_mejores_cuotas
        ORDER BY partido_id, mercado, seleccion, cuota DESC
    """)

    result = db.execute(query)

    cuotas = []
    for row in result:
        cuotas.append({
            "partido_id": row.partido_id,
            "equipo_local": row.equipo_local,
            "equipo_visitante": row.equipo_visitante,
            "fecha_partido": str(row.fecha_partido),
            "mercado": row.mercado,
            "mercado_nombre": row.mercado_nombre,
            "seleccion": row.seleccion,
            "seleccion_nombre": row.seleccion_nombre,
            "linea": row.linea,
            "cuota": float(row.cuota),
            "casa_apuesta": row.casa_apuesta,
            "fecha_captura": str(row.fecha_captura)
        })

    return cuotas


@router.get("/partido/{partido_id}")
def cuotas_por_partido(partido_id: int, db: Session = Depends(get_db)):
    query = text("""
        SELECT
            partido_id,
            equipo_local,
            equipo_visitante,
            fecha_partido,
            mercado,
            mercado_nombre,
            seleccion,
            seleccion_nombre,
            linea,
            cuota,
            casa_apuesta,
            fecha_captura
        FROM vw_mejores_cuotas
        WHERE partido_id = :partido_id
        ORDER BY mercado ASC, seleccion ASC, cuota DESC
    """)

    result = db.execute(query, {"partido_id": partido_id})

    cuotas = []
    for row in result:
        cuotas.append({
            "partido_id": row.partido_id,
            "equipo_local": row.equipo_local,
            "equipo_visitante": row.equipo_visitante,
            "fecha_partido": str(row.fecha_partido),
            "mercado": row.mercado,
            "mercado_nombre": row.mercado_nombre,
            "seleccion": row.seleccion,
            "seleccion_nombre": row.seleccion_nombre,
            "linea": row.linea,
            "cuota": float(row.cuota),
            "casa_apuesta": row.casa_apuesta,
            "fecha_captura": str(row.fecha_captura)
        })

    return cuotas


@router.get("/partido/{partido_id}/mejores")
def mejores_cuotas_por_partido(partido_id: int, db: Session = Depends(get_db)):
    query = text("""
        SELECT DISTINCT ON (partido_id, mercado, seleccion)
            partido_id,
            equipo_local,
            equipo_visitante,
            fecha_partido,
            mercado,
            mercado_nombre,
            seleccion,
            seleccion_nombre,
            linea,
            cuota,
            casa_apuesta,
            fecha_captura
        FROM vw_mejores_cuotas
        WHERE partido_id = :partido_id
        ORDER BY partido_id, mercado, seleccion, cuota DESC
    """)

    result = db.execute(query, {"partido_id": partido_id})

    cuotas = []
    for row in result:
        cuotas.append({
            "partido_id": row.partido_id,
            "equipo_local": row.equipo_local,
            "equipo_visitante": row.equipo_visitante,
            "fecha_partido": str(row.fecha_partido),
            "mercado": row.mercado,
            "mercado_nombre": row.mercado_nombre,
            "seleccion": row.seleccion,
            "seleccion_nombre": row.seleccion_nombre,
            "linea": row.linea,
            "cuota": float(row.cuota),
            "casa_apuesta": row.casa_apuesta,
            "fecha_captura": str(row.fecha_captura)
        })

    return cuotas

@router.get("/partido/{partido_id}/mercado/{mercado}")
def cuotas_por_partido_y_mercado(
    partido_id: int,
    mercado: str,
    db: Session = Depends(get_db)
):
    query = text("""
        SELECT
            partido_id,
            equipo_local,
            equipo_visitante,
            fecha_partido,
            mercado,
            mercado_nombre,
            seleccion,
            seleccion_nombre,
            linea,
            cuota,
            casa_apuesta,
            fecha_captura
        FROM vw_mejores_cuotas
        WHERE partido_id = :partido_id
          AND mercado = :mercado
        ORDER BY seleccion ASC, cuota DESC
    """)

    result = db.execute(query, {
        "partido_id": partido_id,
        "mercado": mercado
    })

    cuotas = []
    for row in result:
        cuotas.append({
            "partido_id": row.partido_id,
            "equipo_local": row.equipo_local,
            "equipo_visitante": row.equipo_visitante,
            "fecha_partido": str(row.fecha_partido),
            "mercado": row.mercado,
            "mercado_nombre": row.mercado_nombre,
            "seleccion": row.seleccion,
            "seleccion_nombre": row.seleccion_nombre,
            "linea": row.linea,
            "cuota": float(row.cuota),
            "casa_apuesta": row.casa_apuesta,
            "fecha_captura": str(row.fecha_captura)
        })

    return cuotas

@router.get("/partido/{partido_id}/mercado/{mercado}/mejores")
def mejores_cuotas_por_partido_y_mercado(
    partido_id: int,
    mercado: str,
    db: Session = Depends(get_db)
):
    query = text("""
        SELECT DISTINCT ON (partido_id, mercado, seleccion)
            partido_id,
            equipo_local,
            equipo_visitante,
            fecha_partido,
            mercado,
            mercado_nombre,
            seleccion,
            seleccion_nombre,
            linea,
            cuota,
            casa_apuesta,
            fecha_captura
        FROM vw_mejores_cuotas
        WHERE partido_id = :partido_id
          AND mercado = :mercado
        ORDER BY partido_id, mercado, seleccion, cuota DESC
    """)

    result = db.execute(query, {
        "partido_id": partido_id,
        "mercado": mercado
    })

    cuotas = []
    for row in result:
        cuotas.append({
            "partido_id": row.partido_id,
            "equipo_local": row.equipo_local,
            "equipo_visitante": row.equipo_visitante,
            "fecha_partido": str(row.fecha_partido),
            "mercado": row.mercado,
            "mercado_nombre": row.mercado_nombre,
            "seleccion": row.seleccion,
            "seleccion_nombre": row.seleccion_nombre,
            "linea": row.linea,
            "cuota": float(row.cuota),
            "casa_apuesta": row.casa_apuesta,
            "fecha_captura": str(row.fecha_captura)
        })

    return cuotas