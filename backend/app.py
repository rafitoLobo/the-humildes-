# backend/app.py
import os
from typing import Dict

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.openapi.docs import (
    get_swagger_ui_html,
    get_swagger_ui_oauth2_redirect_html,
)
from fastapi.openapi.utils import get_openapi
from fastapi.responses import RedirectResponse, Response

# Detecta el path correcto según la versión instalada del bundle
try:
    from swagger_ui_bundle import swagger_ui_3_path as swagger_ui_path
except ImportError:
    from swagger_ui_bundle import swagger_ui_path

# ---- importa TU lógica (nombres en español) ----
from .modelos.simulacion import run_impact_model
from .servicios import nasa, usgs, noa
from .utilidades.io import save_run_to_excel
from .utilidades.geo import bbox_from_point_km

APP_NAME = "Asteroid Risk Platform"
APP_VERSION = "0.1.0"

# URL del simulador (Streamlit) a donde redirigirá /backend/ui/app
SIM_URL = os.getenv("SIM_URL", "http://127.0.0.1:8501")

# ---------- FastAPI ----------
app = FastAPI(docs_url=None, redoc_url=None)

# CORS (UI Streamlit)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Servir Swagger UI **local**
app.mount("/static", StaticFiles(directory=swagger_ui_path), name="static")


# ------------------ Swagger UI offline ------------------
@app.get("/docs", include_in_schema=False)
def docs_offline():
    return get_swagger_ui_html(
        openapi_url="/openapi.json",
        title=f"{APP_NAME} — Docs (offline)",
        swagger_js_url="/static/swagger-ui-bundle.js",
        swagger_css_url="/static/swagger-ui.css",
    )


@app.get("/oauth2-redirect", include_in_schema=False)
def oauth2_redirect():
    return get_swagger_ui_oauth2_redirect_html()


# Fuerza OpenAPI 3.0.x (evita 'Unable to render this definition')
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title=APP_NAME,
        version=APP_VERSION,
        description="Docs offline compatibles con Swagger UI",
        routes=app.routes,
    )
    openapi_schema["openapi"] = "3.0.3"
    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi


# ------------------ Rutas de cortesía / health ------------------
@app.get("/", include_in_schema=False)
def root():
    # Redirige a /docs
    return RedirectResponse(url="/docs")


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    # Evita 404 por favicon si no tienes archivo
    return Response(status_code=204)


@app.get("/ping")
def ping() -> Dict[str, bool]:
    return {"ok": True}


@app.get("/healthz")
def healthz() -> Dict[str, str]:
    return {"status": "ok", "version": APP_VERSION}


# ------------------ Redirección al simulador ------------------
@app.get("/backend/ui/app", include_in_schema=False)
def backend_ui_app():
    """
    Redirige al front de simulación (por ejemplo, Streamlit).
    Cambia SIM_URL con la variable de entorno SIM_URL si usas otro puerto/host.
    """
    return RedirectResponse(url=SIM_URL, status_code=302)


# ------------------ ENDPOINTS API ------------------
@app.get("/api/neows_feed")
def neows_feed(
    start_date: str = Query(..., description="YYYY-MM-DD"),
    end_date: str = Query(..., description="YYYY-MM-DD"),
):
    return nasa.get_neows_feed(start_date, end_date)


@app.get("/api/sentry_summary")
def sentry_summary():
    return nasa.get_sentry_summary()


@app.get("/api/elevation_sample")
def elevation_sample(
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
    km_radius: float = Query(25, gt=0, le=500),
):
    bbox = bbox_from_point_km(lat, lon, km_radius)
    return usgs.get_dem_stats(bbox)


@app.get("/api/tsunami_events_near")
def tsunami_events_near(
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
    km_radius: float = Query(500, gt=0, le=3000),
):
    return noa.get_tsunami_events(lat, lon, km_radius)


# -------- util: wrapper que nunca rompe la respuesta --------
def _safe(fn, default_value):
    try:
        return fn()
    except Exception as e:
        # Añade nota para depurar sin devolver 500
        if isinstance(default_value, dict):
            dv = default_value.copy()
            dv["note"] = f"safe-catch: {e.__class__.__name__}"
            return dv
        return default_value


@app.get("/api/run_simulation")
def run_simulation(
    diameter_m: float = Query(..., gt=0),
    velocity_kms: float = Query(..., gt=0),
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
    angle_deg: float = Query(45, ge=0, le=90),
    density_kgm3: float = Query(3000, gt=0),
    save_excel: bool = Query(False),
):
    # 1) Modelo principal
    result = run_impact_model(diameter_m, velocity_kms, lat, lon, angle_deg, density_kgm3)

    # Guarda también los inputs (útil para Excel/CSV)
    result.setdefault(
        "inputs",
        {
            "diameter_m": diameter_m,
            "velocity_kms": velocity_kms,
            "angle_deg": angle_deg,
            "density_kgm3": density_kgm3,
            "impact_lat": lat,
            "impact_lon": lon,
        },
    )

    # 2) Contexto con capturas (si una API cae, no devolvemos 500)
    bbox = bbox_from_point_km(lat, lon, 50)
    result["context"] = {
        "elevation_stats": _safe(lambda: usgs.get_dem_stats(bbox), {"source": "USGS 3DEP"}),
        "nearby_tsunami": _safe(
            lambda: noa.get_tsunami_events(lat, lon, 1000),
            {"count": 0, "events": []},
        ),
        "recent_quakes": _safe(
            lambda: usgs.get_recent_earthquakes(lat, lon, 1000, minmag=5.0),
            {"type": "FeatureCollection", "features": []},
        ),
    }

    # 3) Guardado robusto: Excel si se puede; si no, io.py devolverá CSV.
    if save_excel:
        try:
            result["excel_path"] = save_run_to_excel(result)
        except Exception as e:
            # No rompemos la respuesta; informamos el problema
            result["excel_error"] = f"{e.__class__.__name__}: {e}"

    return result


# (Opcional) ejecutar con: python -m uvicorn backend.app:app --reload --port 8000
if __name__ == "__main__":
    import uvicorn

    uvicorn.run("backend.app:app", host="127.0.0.1", port=int(os.getenv("PORT", "8000")), reload=True)
