from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from database import get_db

router = APIRouter(
    prefix="/comparador",
    tags=["Comparador"]
)


@router.get("/partido/{partido_id}/mercado/{mercado}")
def comparar_cuotas_por_partido_y_mercado(
    partido_id: int,
    mercado: str,
    db: Session = Depends(get_db)
):
    query = text("""
        WITH mercado_filtrado AS (
            SELECT id, codigo, nombre
            FROM mercado
            WHERE codigo = :mercado
        ),
        ultimas AS (
            SELECT DISTINCT ON (
                c.partido_id,
                c.mercado_id,
                c.seleccion_id,
                c.casa_apuesta_id,
                c.linea
            )
                c.*
            FROM cuota c
            JOIN mercado_filtrado mf ON mf.id = c.mercado_id
            WHERE c.partido_id = :partido_id
            ORDER BY
                c.partido_id,
                c.mercado_id,
                c.seleccion_id,
                c.casa_apuesta_id,
                c.linea,
                c.fecha_captura DESC
        )
        SELECT
            p.id AS partido_id,
            p.equipo_local,
            p.equipo_visitante,
            p.fecha_partido,
            mf.codigo AS mercado,
            mf.nombre AS mercado_nombre,
            sm.codigo AS seleccion,
            sm.nombre AS seleccion_nombre,
            u.linea,
            u.cuota,
            ca.nombre AS casa_apuesta,
            u.fecha_captura
        FROM ultimas u
        JOIN partido p ON p.id = u.partido_id
        JOIN mercado_filtrado mf ON mf.id = u.mercado_id
        JOIN casa_apuesta ca ON ca.id = u.casa_apuesta_id
        JOIN selecciones_mercado sm ON sm.id = u.seleccion_id
        ORDER BY sm.codigo ASC, u.linea ASC, ca.nombre ASC;
    """)

    result = db.execute(query, {
        "partido_id": partido_id,
        "mercado": mercado
    })

    rows = result.fetchall()

    if not rows:
        return {
            "mensaje": "No se encontraron cuotas para este partido y mercado",
            "partido_id": partido_id,
            "mercado": mercado
        }

    primera_fila = rows[0]

    respuesta = {
        "partido": {
            "partido_id": primera_fila.partido_id,
            "equipo_local": primera_fila.equipo_local,
            "equipo_visitante": primera_fila.equipo_visitante,
            "fecha_partido": str(primera_fila.fecha_partido)
        },
        "mercado": {
            "codigo": primera_fila.mercado,
            "nombre": primera_fila.mercado_nombre
        },
        "comparacion": []
    }

    selecciones = {}

    # Agrupamos las cuotas por selección y línea.
    # Esto es importante para mercados como over/under 2.5, over/under 3.5, hándicap, etc.
    for row in rows:
        clave_seleccion = f"{row.seleccion}_{row.linea}"

        if clave_seleccion not in selecciones:
            selecciones[clave_seleccion] = {
                "seleccion": row.seleccion,
                "seleccion_nombre": row.seleccion_nombre,
                "linea": row.linea,
                "cuotas": []
            }

        selecciones[clave_seleccion]["cuotas"].append({
            "casa_apuesta": row.casa_apuesta,
            "cuota": float(row.cuota),
            "fecha_captura": str(row.fecha_captura)
        })

    # Calculamos mejor cuota, promedio y ventaja por cada selección.
    for seleccion_data in selecciones.values():
        cuotas = seleccion_data["cuotas"]

        valores_cuotas = [item["cuota"] for item in cuotas]

        mejor_cuota = max(valores_cuotas)
        cuota_promedio = sum(valores_cuotas) / len(valores_cuotas)

        diferencia_vs_promedio = mejor_cuota - cuota_promedio

        if cuota_promedio > 0:
            porcentaje_ventaja = (diferencia_vs_promedio / cuota_promedio) * 100
        else:
            porcentaje_ventaja = 0

        mejor_casas = [
            item["casa_apuesta"]
            for item in cuotas
            if item["cuota"] == mejor_cuota
        ]

        for item in cuotas:
            item["es_mejor"] = item["cuota"] == mejor_cuota

        seleccion_data["mejor_cuota"] = round(mejor_cuota, 2)
        seleccion_data["mejor_casa"] = mejor_casas[0]
        seleccion_data["mejores_casas"] = mejor_casas
        seleccion_data["cuota_promedio"] = round(cuota_promedio, 2)
        seleccion_data["diferencia_vs_promedio"] = round(diferencia_vs_promedio, 2)
        seleccion_data["porcentaje_ventaja"] = round(porcentaje_ventaja, 2)

    respuesta["comparacion"] = list(selecciones.values())

    return respuesta

@router.get("/partido/{partido_id}/mercado/{mercado}/cuotas")
def comparar_todas_cuotas_por_partido_y_mercado(
    partido_id: int,
    mercado: str,
    db: Session = Depends(get_db)
):
    query = text("""
        WITH mercado_filtrado AS (
            SELECT id, codigo, nombre
            FROM mercado
            WHERE codigo = :mercado
        ),
        ultimas AS (
            SELECT DISTINCT ON (
                c.partido_id,
                c.mercado_id,
                c.seleccion_id,
                c.casa_apuesta_id,
                c.linea
            )
                c.*
            FROM cuota c
            JOIN mercado_filtrado mf
                ON mf.id = c.mercado_id
            WHERE c.partido_id = :partido_id
            ORDER BY
                c.partido_id,
                c.mercado_id,
                c.seleccion_id,
                c.casa_apuesta_id,
                c.linea,
                c.fecha_captura DESC
        )
        SELECT
            p.id AS partido_id,
            p.equipo_local,
            p.equipo_visitante,
            p.fecha_partido,
            mf.codigo AS mercado,
            mf.nombre AS mercado_nombre,
            sm.codigo AS seleccion,
            sm.nombre AS seleccion_nombre,
            u.linea,
            u.cuota,
            ca.nombre AS casa_apuesta,
            u.fecha_captura
        FROM ultimas u
        JOIN partido p
            ON p.id = u.partido_id
        JOIN mercado_filtrado mf
            ON mf.id = u.mercado_id
        JOIN casa_apuesta ca
            ON ca.id = u.casa_apuesta_id
        JOIN selecciones_mercado sm
            ON sm.id = u.seleccion_id
        ORDER BY
            sm.codigo,
            u.linea,
            ca.nombre
    """)

    result = db.execute(query, {
        "partido_id": partido_id,
        "mercado": mercado
    })

    rows = result.fetchall()

    if not rows:
        return {
            "mensaje": "No se encontraron cuotas para este partido y mercado",
            "partido_id": partido_id,
            "mercado": mercado
        }

    primera_fila = rows[0]

    respuesta = {
        "partido": {
            "partido_id": primera_fila.partido_id,
            "equipo_local": primera_fila.equipo_local,
            "equipo_visitante": primera_fila.equipo_visitante,
            "fecha_partido": str(primera_fila.fecha_partido)
        },
        "mercado": {
            "codigo": primera_fila.mercado,
            "nombre": primera_fila.mercado_nombre
        },
        "comparacion": []
    }

    selecciones = {}

    for row in rows:
        clave_seleccion = f"{row.seleccion}_{row.linea}"

        if clave_seleccion not in selecciones:
            selecciones[clave_seleccion] = {
                "seleccion": row.seleccion,
                "seleccion_nombre": row.seleccion_nombre,
                "linea": row.linea,
                "cuotas": []
            }

        selecciones[clave_seleccion]["cuotas"].append({
            "casa_apuesta": row.casa_apuesta,
            "cuota": float(row.cuota),
            "fecha_captura": str(row.fecha_captura)
        })

    for seleccion_data in selecciones.values():
        cuotas = seleccion_data["cuotas"]
        valores_cuotas = [item["cuota"] for item in cuotas]

        mejor_cuota = max(valores_cuotas)
        cuota_promedio = sum(valores_cuotas) / len(valores_cuotas)
        diferencia_vs_promedio = mejor_cuota - cuota_promedio

        porcentaje_ventaja = (
            (diferencia_vs_promedio / cuota_promedio) * 100
            if cuota_promedio > 0
            else 0
        )

        mejores_casas = [
            item["casa_apuesta"]
            for item in cuotas
            if item["cuota"] == mejor_cuota
        ]

        for item in cuotas:
            item["es_mejor"] = item["cuota"] == mejor_cuota

        seleccion_data["mejor_cuota"] = round(mejor_cuota, 2)
        seleccion_data["mejor_casa"] = mejores_casas[0]
        seleccion_data["mejores_casas"] = mejores_casas
        seleccion_data["cuota_promedio"] = round(cuota_promedio, 2)
        seleccion_data["diferencia_vs_promedio"] = round(diferencia_vs_promedio, 2)
        seleccion_data["porcentaje_ventaja"] = round(porcentaje_ventaja, 2)

    respuesta["comparacion"] = list(selecciones.values())

    return respuesta

@router.get("/partido/{partido_id}/mercado/{mercado}/historial")
def historial_cuotas(
    partido_id: int,
    mercado: str,
    seleccion: str | None = None,
    linea: float | None = None,
    db: Session = Depends(get_db)
):
    query = text("""
        SELECT *
        FROM vw_cuotas_historial
        WHERE partido_id = :partido_id
          AND mercado = :mercado
          AND (:seleccion IS NULL OR seleccion = :seleccion)
          AND (:linea IS NULL OR linea = :linea)
        ORDER BY fecha_captura ASC
    """)

    return db.execute(query, {
        "partido_id": partido_id,
        "mercado": mercado,
        "seleccion": seleccion,
        "linea": linea
    }).mappings().all()