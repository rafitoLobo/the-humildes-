# ui/app.py
import os
import requests, streamlit as st
import plotly.graph_objects as go
import pandas as pd
from datetime import datetime
from math import sin, cos, radians, asin, atan2
import numpy as np

# ---------- Config & assets ----------
EARTH_TEXTURE = os.getenv("EARTH_TEXTURE", "assets/earth.jpeg")
try:
    from PIL import Image
except Exception:
    Image = None

def _get_backend_url() -> str:
    env = os.getenv("BACKEND_URL")
    if env:
        return env
    try:
        return st.secrets["BACKEND_URL"]  # sólo si existe
    except Exception:
        return "http://127.0.0.1:8000"

BACKEND = _get_backend_url()

# URL de retorno a index.py (Flask)
INDEX_URL = os.getenv("INDEX_URL", "http://127.0.0.1:5000/")

st.set_page_config(
    page_title="Simulacion de caida de meteorito— Demo (Hackatón)",
    layout="wide"
)

# ================== TEMA ==================
NAVY_DARK   = "#0B153A"   # fondo principal
NAVY_MID    = "#0C1B44"   # segundo tono (degradado)
CARD_BG     = "#0F2248"   # paneles / cuadros
ACCENT_YEL  = "#FFD60A"   # botones / acento
TEXT_WHITE  = "#FFFFFF"   # texto base

st.markdown(f"""
<style>
:root {{
  --bg1: {NAVY_DARK};
  --bg2: {NAVY_MID};
  --card: {CARD_BG};
  --text: {TEXT_WHITE};
  --accent: {ACCENT_YEL};
}}
html, body, [data-testid="stAppViewContainer"], .stApp {{
  background: linear-gradient(180deg, var(--bg1) 0%, var(--bg2) 100%) !important;
  color: var(--text) !important;
}}
[data-testid="stHeader"] {{ background: transparent !important; }}
h1, h2, h3, h4, h5, h6 {{ color: var(--text) !important; }}
[data-testid="stSidebar"] {{
  background-color: var(--bg1) !important;
  color: var(--text) !important;
}}
label, .stCheckbox, .stSelectbox, .stSlider, .stNumberInput {{
  color: var(--text) !important;
}}
.stButton button, .stDownloadButton button {{
  background-color: var(--accent) !important;
  color: var(--bg1) !important;
  border: none !important;
  border-radius: 8px !important;
  font-weight: 700 !important;
}}
.stButton button:hover, .stDownloadButton button:hover {{ filter: brightness(1.05) !important; }}
[data-testid="stMetricLabel"] {{ color: var(--accent) !important; }}
[data-testid="stMetricValue"], [data-testid="stMetricDelta"] {{ color: var(--text) !important; }}

/* Botón de volver (fallback cuando no existe st.link_button) */
a.back-btn {{
  display:inline-block; padding:.6rem 1rem;
  background: var(--accent); color: var(--bg1) !important;
  border-radius:8px; text-decoration:none; font-weight:800;
}}
a.back-btn:hover {{ filter: brightness(1.05); }}
</style>
""", unsafe_allow_html=True)

# Título en amarillo (solamente este h1)
st.markdown(
    "<h1 style='color:#FFD60A; margin-top:0'>Simulacion de caida de meteorito— Demo (Hackatón)</h1>",
    unsafe_allow_html=True
)

# ---------- Overlay de CARGA centrado ----------
def start_loading(msg: str = "Generando simulación…"):
    """
    Muestra un overlay de carga centrado con un spinner.
    Devuelve un placeholder que debes .empty() para ocultar.
    """
    ph = st.empty()
    ph.markdown(f"""
    <div id="loading-overlay">
      <div class="loader"></div>
      <div class="loading-text">{msg}</div>
    </div>
    <style>
      #loading-overlay {{
        position: fixed; inset: 0;
        background: rgba(11,21,58,0.92);
        display: flex; flex-direction: column;
        align-items: center; justify-content: center;
        z-index: 1000;
      }}
      #loading-overlay .loader {{
        width: 90px; height: 90px; border-radius: 50%;
        border: 6px solid rgba(255,255,255,0.15);
        border-top-color: {ACCENT_YEL};
        animation: spin 1s linear infinite;
        margin-bottom: 14px;
      }}
      #loading-overlay .loading-text {{
        color: {ACCENT_YEL}; font-weight: 800; font-size: 1.15rem;
        letter-spacing: .5px;
      }}
      @keyframes spin {{ from {{transform: rotate(0deg);}} to {{transform: rotate(360deg);}} }}
    </style>
    """, unsafe_allow_html=True)
    return ph

with st.sidebar:
    st.header("Parámetros del impacto")
    diameter = st.slider("Diámetro (m)", 5, 500, 120, step=5)
    velocity = st.slider("Velocidad (km/s)", 5.0, 70.0, 20.0, step=0.5)
    angle = st.slider("Ángulo (°)", 10, 90, 45, step=1)
    density = st.slider("Densidad (kg/m³)", 500, 8000, 3000, step=50)
    lat = st.number_input("Latitud", value=-16.5, step=0.1, format="%.4f")
    lon = st.number_input("Longitud", value=-68.15, step=0.1, format="%.4f")
    save_excel = st.checkbox("Guardar corrida en Excel", value=True)
    run = st.button("Simular")

    # --- Botón Volver a index.py ---
    st.divider()
    try:
        # Streamlit 1.25+ suele tener link_button
        st.link_button("← Volver al inicio", INDEX_URL, type="secondary")
    except Exception:
        st.markdown(f"<a class='back-btn' href='{INDEX_URL}' target='_self'>← Volver al inicio</a>", unsafe_allow_html=True)

placeholder = st.empty()
msg = st.empty()

# ---------- helpers ----------
def format_sci(x: float, sig: int = 3) -> str:
    s = f"{x:.{sig}e}"
    mant, exp = s.split("e")
    exp = exp.replace("+", "")
    if exp.startswith("0"): exp = exp.lstrip("0")
    if exp.startswith("-0"): exp = "-" + exp[2:]
    return f"{mant}×10<sup>{exp}</sup>"

def reverse_geocode(lat: float, lon: float) -> str:
    try:
        r = requests.get(
            "https://nominatim.openstreetmap.org/reverse",
            params={"lat": lat, "lon": lon, "format": "jsonv2"},
            headers={"User-Agent": "AsteroidRiskDemo/1.0"},
            timeout=10,
        )
        r.raise_for_status()
        j = r.json()
        addr = j.get("address", {}) or {}
        place = addr.get("city") or addr.get("town") or addr.get("village") or addr.get("hamlet")
        region = addr.get("state") or addr.get("region")
        country = addr.get("country")
        parts = [p for p in [place, region, country] if p]
        return ", ".join(parts) if parts else (j.get("display_name") or f"{lat:.4f}, {lon:.4f}")
    except Exception:
        return f"{lat:.4f}, {lon:.4f}"

def build_overlay_annotation(energy_mt, energy_j, place_text, severe_r, light_r, tsu_rmax):
    text = (
        f"<b>Ficha del impacto</b><br>"
        f"▶️ Fuerza: {energy_mt:.2f} Mt TNT<br>"
        f"▶️ Energía: {format_sci(energy_j, 3)} J<br>"
        f"▶️ Lugar: {place_text}<br>"
        f"▶️ Daño severo: {severe_r:.1f} km<br>"
        f"▶️ Daño leve: {light_r:.1f} km<br>"
        f"▶️ Tsunami (escala): {tsu_rmax:.1f} km"
    )
    return dict(
        xref="paper", yref="paper", x=0.9, y=0.3,
        xanchor="left", yanchor="top",
        text=text, showarrow=False, align="left",
        bgcolor="rgba(11,21,58,0.86)",
        bordercolor="#FFD60A", borderwidth=1,
        font=dict(size=12, color="#FFFFFF")
    )

def build_local_row(diameter, velocity, angle, density, lat, lon, data) -> pd.DataFrame:
    ts = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    fp = data["footprints_km"]
    row = {
        "ts": ts, "diameter_m": diameter, "velocity_kms": velocity, "angle_deg": angle,
        "density_kgm3": density, "impact_lat": lat, "impact_lon": lon,
        "energy_J": data["energy"]["joules"], "energy_Mt": data["energy"]["megatons_TNT"],
        "severe_blast_km": fp["severe_blast_km"], "light_damage_km": fp["light_damage_km"],
        "tsunami_scale_km": fp.get("tsunami_source_scale_km", 0.0),
    }
    return pd.DataFrame([row])

# ---------- 3D helpers ----------
EARTH_R_KM = 6371.0

def ll_to_xyz(lat_deg: float, lon_deg: float, R: float = 1.0):
    lat = radians(lat_deg); lon = radians(lon_deg)
    x = R * cos(lat) * cos(lon)
    y = R * cos(lat) * sin(lon)
    z = R * sin(lat)
    return x, y, z

def sphere_mesh(R: float = 1.0, nu: int = 70, nv: int = 140):
    u = np.linspace(0, np.pi, nu); v = np.linspace(0, 2*np.pi, nv)
    uu, vv = np.meshgrid(u, v, indexing="ij")
    x = R * np.sin(uu) * np.cos(vv)
    y = R * np.sin(uu) * np.sin(vv)
    z = R * np.cos(uu)
    return x, y, z

def ring_xyz_on_sphere(lat0_deg: float, lon0_deg: float, radius_km: float,
                       R: float = 1.0, n: int = 240, lift: float = 0.003):
    if radius_km <= 0:
        x0, y0, z0 = ll_to_xyz(lat0_deg, lon0_deg, R*(1+lift))
        return [x0], [y0], [z0]
    d = radius_km / EARTH_R_KM
    lat1 = radians(lat0_deg); lon1 = radians(lon0_deg)
    xs, ys, zs = [], [], []
    for k in range(n+1):
        brg = 2*np.pi * k / n
        lat2 = asin(sin(lat1)*cos(d) + cos(lat1)*sin(d)*cos(brg))
        lon2 = lon1 + atan2(sin(brg)*sin(d)*cos(lat1), cos(d) - sin(lat1)*sin(lat2))
        x, y, z = ll_to_xyz(np.degrees(lat2), np.degrees(lon2), R*(1+lift))
        xs.append(x); ys.append(y); zs.append(z)
    return xs, ys, zs

def latitude_circle(lat_deg: float, R: float = 1.0, n: int = 181, lift: float = 0.002):
    lat = radians(lat_deg); lons = np.linspace(-np.pi, np.pi, n)
    x = (R*(1+lift)) * np.cos(lat) * np.cos(lons)
    y = (R*(1+lift)) * np.cos(lat) * np.sin(lons)
    z = (R*(1+lift)) * np.ones_like(lons) * np.sin(lat)
    return x, y, z

def longitude_circle(lon_deg: float, R: float = 1.0, n: int = 181, lift: float = 0.002):
    lon = radians(lon_deg); lats = np.linspace(-np.pi/2, np.pi/2, n)
    x = (R*(1+lift)) * np.cos(lats) * np.cos(lon)
    y = (R*(1+lift)) * np.cos(lats) * np.sin(lon)
    z = (R*(1+lift)) * np.sin(lats)
    return x, y, z

# === Localización robusta de la textura ===
def find_earth_texture() -> str | None:
    candidates = []
    if EARTH_TEXTURE:
        candidates.append(EARTH_TEXTURE)
    candidates += ["assets/earth.jpeg", "assets/earth.jpg"]
    here = os.path.dirname(os.path.abspath(__file__))
    candidates += [
        os.path.join(here, "assets", "earth.jpeg"),
        os.path.join(here, "assets", "earth.jpg"),
    ]
    for p in candidates:
        if p and os.path.exists(p):
            return p
    return None

# === Carga (resize ligero) ===
def load_earth_texture(path: str, max_size: int = 360):
    if Image is None or not path:
        return None
    try:
        img = Image.open(path).convert("RGB")
        w, h = img.size
        scale = min(max_size / max(w, h), 1.0)
        if scale < 1.0:
            img = img.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
        return np.array(img)
    except Exception:
        return None

def textured_sphere_pointcloud(img_rgb: np.ndarray, R: float = 1.0):
    H, W, _ = img_rgb.shape
    lats = np.linspace(np.pi/2, -np.pi/2, H)
    lons = np.linspace(-np.pi, np.pi, W, endpoint=False)
    lon_grid, lat_grid = np.meshgrid(lons, lats)
    x = R * np.cos(lat_grid) * np.cos(lon_grid)
    y = R * np.cos(lat_grid) * np.sin(lon_grid)
    z = R * np.sin(lat_grid)
    colors = [f"rgb({r},{g},{b})" for r, g, b in img_rgb.reshape(-1, 3)]
    return x.ravel(), y.ravel(), z.ravel(), colors

def dynamic_camera_for(lat_deg: float, lon_deg: float, R: float, dist_factor: float = 2.2):
    tx, ty, tz = ll_to_xyz(lat_deg, lon_deg, R)
    n = np.array([tx, ty, tz], dtype=float)
    n_norm = np.linalg.norm(n) or 1.0
    n = n / n_norm
    up_guess = np.array([0.0, 0.0, 1.0], dtype=float)
    if abs(float(np.dot(up_guess, n))) > 0.9:
        up_guess = np.array([0.0, 1.0, 0.0], dtype=float)
    right = np.cross(n, up_guess)
    r_norm = np.linalg.norm(right) or 1.0
    right = right / r_norm
    up = np.cross(right, n)
    up = up / (np.linalg.norm(up) or 1.0)
    eye = n * (R * dist_factor)
    return dict(
        eye=dict(x=float(eye[0]), y=float(eye[1]), z=float(eye[2])),
        up=dict(x=float(up[0]), y=float(up[1]), z=float(up[2])),
    )

# ---------------- main ----------------
if run:
    # ----- Mostrar overlay de carga -----
    loading_ph = start_loading("Generando simulación…")

    # 1) Backend
    try:
        resp = requests.get(
            f"{BACKEND}/api/run_simulation",
            params={
                "diameter_m": diameter, "velocity_kms": velocity, "lat": lat,
                "lon": lon, "angle_deg": angle, "density_kgm3": density,
                "save_excel": str(save_excel).lower(),
            },
            timeout=20,
        )
        resp.raise_for_status(); data = resp.json()
    except Exception as e:
        loading_ph.empty()
        msg.error(f"Error llamando al backend: {e}")
        st.stop()

    energy_mt = data["energy"]["megatons_TNT"]
    energy_j  = data["energy"]["joules"]
    fp = data["footprints_km"]
    severe_r = fp["severe_blast_km"]
    light_r  = fp["light_damage_km"]
    tsu_rmax = max(0.0, fp.get("tsunami_source_scale_km", 0.0))
    place_text = reverse_geocode(lat, lon)
    overlay = build_overlay_annotation(energy_mt, energy_j, place_text, severe_r, light_r, tsu_rmax)

    # 2) Geometría base
    R = 0.5
    Xs, Ys, Zs = sphere_mesh(R=R, nu=70, nv=140)

    xs_sev, ys_sev, zs_sev = ring_xyz_on_sphere(lat, lon, severe_r, R=R)
    xs_lev, ys_lev, zs_lev = ring_xyz_on_sphere(lat, lon, light_r,  R=R)
    xi, yi, zi = ll_to_xyz(lat, lon, R)

    # Cámara inicial hacia el impacto
    SCENE_RANGE = R * 1.25
    base_cam = dynamic_camera_for(lat, lon, R, dist_factor=2.2)

    # Textura
    tex_path = find_earth_texture()
    earth_img = load_earth_texture(tex_path, max_size=360) if tex_path else None
    if earth_img is None:
        st.sidebar.warning("No se encontró la textura en 'assets/earth.jpeg' o 'assets/earth.jpg'. Se usará esfera sólida.")

    earth_trace = None
    surface_trace = None
    if earth_img is not None:
        tx, ty, tz, tcolor = textured_sphere_pointcloud(earth_img, R=R * 1.0008)
        earth_trace = go.Scatter3d(
            x=tx, y=ty, z=tz, mode="markers", name="Tierra (textura)",
            marker=dict(size=2, color=tcolor, opacity=1.0),
            hoverinfo="skip", showlegend=False
        )
    else:
        surface_trace = go.Surface(
            x=Xs, y=Ys, z=Zs, showscale=False, name="Tierra",
            colorscale="Earth", opacity=1.0,
            lighting=dict(ambient=0.6, diffuse=0.8, specular=0.1, roughness=0.8),
            lightposition=dict(x=1, y=2, z=0.5),
        )

    # Rejilla (opcional)
    grid_traces = []
    for pl in [-60, -30, 0, 30, 60]:
        gx, gy, gz = latitude_circle(pl, R=R)
        grid_traces.append(go.Scatter3d(
            x=gx, y=gy, z=gz, mode="lines",
            line=dict(width=1, color="rgba(255,255,255,0.25)"),
            opacity=0.25, showlegend=False
        ))
    for ml in [-120, -60, 0, 60, 120]:
        gx, gy, gz = longitude_circle(ml, R=R)
        grid_traces.append(go.Scatter3d(
            x=gx, y=gy, z=gz, mode="lines",
            line=dict(width=1, color="rgba(255,255,255,0.25)"),
            opacity=0.25, showlegend=False
        ))

    # --- TRACES con hover en NEGRO ---
    data_traces = [
        go.Scatter3d(
            x=[], y=[], z=[], mode="lines", name="Frente de onda (blast)",
            line=dict(width=7, color="#ff7f0e"),
            hoverlabel=dict(font=dict(color="#000000"), bgcolor="#FFFFFF")
        ),
        go.Scatter3d(
            x=[], y=[], z=[], mode="lines", name="Frente de tsunami",
            line=dict(width=7, color="#00c8ff"),
            hoverlabel=dict(font=dict(color="#000000"), bgcolor="#FFFFFF")
        ),
        go.Scatter3d(
            x=xs_sev, y=ys_sev, z=zs_sev, mode="lines", name="Daño severo (ref)",
            line=dict(width=3, color="#d62728"),
            hoverlabel=dict(font=dict(color="#000000"), bgcolor="#FFFFFF")
        ),
        go.Scatter3d(
            x=xs_lev, y=ys_lev, z=zs_lev, mode="lines", name="Daño leve (ref)",
            line=dict(width=3, color="#ffc107"),
            hoverlabel=dict(font=dict(color="#000000"), bgcolor="#FFFFFF")
        ),
        go.Scatter3d(
            x=[xi], y=[yi], z=[zi], mode="markers", name="Impacto",
            marker=dict(size=6, color="#ffffff"),
            hoverlabel=dict(font=dict(color="#000000"), bgcolor="#FFFFFF")
        ),
    ]
    if earth_trace is not None:
        data_traces.append(earth_trace)
    if surface_trace is not None:
        data_traces.append(surface_trace)
    data_traces.extend(grid_traces)

    fig = go.Figure()
    for tr in data_traces:
        fig.add_trace(tr)

    # 3) Frames SOLO para ondas
    steps = 20
    wave_names = [f"w{i}" for i in range(steps + 1)]
    frames = []
    for i in range(steps + 1):
        r_blast = light_r * (i / steps)
        xb, yb, zb = ring_xyz_on_sphere(lat, lon, r_blast, R=R)
        r_tsu = tsu_rmax * (i / steps)
        if tsu_rmax > 0:
            xt, yt, zt = ring_xyz_on_sphere(lat, lon, r_tsu, R=R)
        else:
            xt, yt, zt = [], [], []
        frames.append(go.Frame(
            name=f"w{i}",
            data=[
                go.Scatter3d(x=xb, y=yb, z=zb, mode="lines"),
                go.Scatter3d(x=xt, y=yt, z=zt, mode="lines"),
            ],
            traces=[0, 1]
        ))
    fig.frames = frames

    # 4) Layout
    fig.update_layout(
        legend=dict(font=dict(color="#FFFFFF")),
        hoverlabel=dict(font=dict(color="#FFFFFF"), bgcolor="#FFFFFF"),
        title=f"{place_text} — Energía {energy_mt:.2f} Mt | Severo {severe_r:.1f} km | Leve {light_r:.1f} km",
        paper_bgcolor=NAVY_DARK,
        font=dict(color=TEXT_WHITE),
        title_font=dict(color=TEXT_WHITE),
        scene=dict(
            bgcolor=NAVY_DARK,
            aspectmode="data",
            xaxis=dict(visible=False, range=[-SCENE_RANGE, SCENE_RANGE], autorange=False),
            yaxis=dict(visible=False, range=[-SCENE_RANGE, SCENE_RANGE], autorange=False),
            zaxis=dict(visible=False, range=[-SCENE_RANGE, SCENE_RANGE], autorange=False),
            camera=base_cam,
            uirevision="persist",
            dragmode="turntable",
        ),
        annotations=[overlay],
        updatemenus=[{
            "type": "buttons", "direction": "left", "x": 0.02, "y": 0.02,
            "buttons": [
                {"label": "▶️ Ondas", "method": "animate",
                 "args": [wave_names,
                          {"mode": "immediate", "fromcurrent": True,
                           "frame": {"duration": 120, "redraw": True},
                           "transition": {"duration": 0}}]},
                {"label": "⏹️ Stop", "method": "animate",
                 "args": [[None],
                          {"mode": "immediate",
                           "frame": {"duration": 0, "redraw": True},
                           "transition": {"duration": 0}}]},
            ],
        }],
        showlegend=True,
    )

    # ----- Ocultar overlay y renderizar -----
    loading_ph.empty()
    placeholder.plotly_chart(fig, use_container_width=True)

    # 6) Ficha del impacto (resumen)
    st.subheader("Ficha del impacto")
    c1, c2, c3 = st.columns(3)
    c1.metric("Fuerza del impacto", f"{energy_mt:.2f} Mt TNT", delta=f"{energy_j:,.0f} J")
    c2.metric("Lugar", place_text, delta=f"Lat {lat:.4f}, Lon {lon:.4f}")
    c3.metric("Daños estimados", f"Severo {severe_r:.1f} km",
              delta=f"Leve {light_r:.1f} km · Tsunami {tsu_rmax:.1f} km")

    # 7) Guardado
    if save_excel:
        excel_path = data.get("excel_path")
        if excel_path:
            st.success(f"Registro guardado en el servidor: {excel_path}")
