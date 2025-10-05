# backend
import math
from dataclasses import dataclass

@dataclass
class ImpactInputs:
    diameter_m: float
    velocity_kms: float
    angle_deg: float
    density_kgm3: float

def kinetic_energy_joules(diameter_m, velocity_kms, density_kgm3):
    r = diameter_m / 2.0
    volume = (4/3) * math.pi * r**3
    mass = volume * density_kgm3
    v_ms = velocity_kms * 1000
    return 0.5 * mass * v_ms**2

def tnt_equivalent_megatons(E_j):
    #1 TNT ≈ 4.184e9 
    return E_j / 4.184e15  

def approximate_damage_radii_km(E_j, angle_deg):
    """
    Reglas de pulgar (muy simplificadas):
    - onda de choque severa ~ k1 * E^(1/3)
    - rotura de ventanas ~ k2 * E^(1/3)
    - tsunami inicial (si océano) ~ k3 * E^(1/4) (no lineal, placeholder)
    Coeficientes didácticos, ajustables.
    """
    E13 = E_j ** (1/3)
    k1, k2, k3 = 0.8e-3, 2.5e-3, 1.2e-2 
    shock_km = k1 * E13
    windows_km = k2 * E13
    tsunami_initial_km = k3 * (E_j ** 0.25)
    # ángulos bajo  
    angle_factor = max(0.5, math.sin(math.radians(angle_deg)))
    return {
        "severe_blast_km": shock_km * angle_factor,
        "light_damage_km": windows_km * angle_factor,
        "tsunami_source_scale_km": tsunami_initial_km * angle_factor
    }

def run_impact_model(diameter_m, velocity_kms, lat, lon, angle_deg, density_kgm3):
    E_j = kinetic_energy_joules(diameter_m, velocity_kms, density_kgm3)
    mt = tnt_equivalent_megatons(E_j)
    radii = approximate_damage_radii_km(E_j, angle_deg)
    return {
        "inputs": {
            "diameter_m": diameter_m, "velocity_kms": velocity_kms,
            "angle_deg": angle_deg, "density_kgm3": density_kgm3,
            "impact_lat": lat, "impact_lon": lon
        },
        "energy": {"joules": E_j, "megatons_TNT": mt},
        "footprints_km": radii
    }
