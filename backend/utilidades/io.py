# backend/utils/io.py
import os, time
import pandas as pd

OUT_DIR = os.path.join("data", "runs")
os.makedirs(OUT_DIR, exist_ok=True)

def flatten_for_excel(run_result: dict) -> dict:
    inputs = run_result.get("inputs", {})
    energy = run_result.get("energy", {})
    fp = run_result.get("footprints_km", {})
    ctx = run_result.get("context", {})
    elev = (ctx.get("elevation_stats") or {})
    return {
        "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
        "diameter_m": inputs.get("diameter_m"),
        "velocity_kms": inputs.get("velocity_kms"),
        "angle_deg": inputs.get("angle_deg"),
        "density_kgm3": inputs.get("density_kgm3"),
        "impact_lat": inputs.get("impact_lat"),
        "impact_lon": inputs.get("impact_lon"),
        "energy_J": energy.get("joules"),
        "energy_Mt": energy.get("megatons_TNT"),
        "severe_blast_km": fp.get("severe_blast_km"),
        "light_damage_km": fp.get("light_damage_km"),
        "tsunami_source_scale_km": fp.get("tsunami_source_scale_km"),
        "elev_source": elev.get("source"),
    }

def save_run_to_excel(run_result: dict) -> str:
    row = flatten_for_excel(run_result)
    path = os.path.join(OUT_DIR, "simulations.xlsx")
    if os.path.exists(path):
        df = pd.read_excel(path)
        df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
    else:
        df = pd.DataFrame([row])
    df.to_excel(path, index=False)
    return path
