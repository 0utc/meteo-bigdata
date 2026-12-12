"""
collect_nasa_hourly.py
Collecte des données météorologiques HORAIRES uniquement pour le MAROC (2001-2025).
- 40 paramètres météo (2 requêtes de 20 paramètres par ville/an) + 8 métadonnées = 48 colonnes.
- 100 villes marocaines × 25 ans (2001-2025) ≈ 21,9 millions de lignes ≈ 5,3 Go.
- Reprise automatique grâce au fichier .done.
"""

import csv
import os
import time
import requests

API_URL = "https://power.larc.nasa.gov/api/temporal/hourly/point"

# Lot 1 (20 paramètres : température, humidité, pluie, pression, vent, rayonnement)
PARAMS_BATCH_1 = [
    "T2M",                # Température à 2m (°C)
    "T2MDEW",             # Point de rosée à 2m (°C)
    "T2MWET",             # Température thermomètre mouillé (°C)
    "TS",                 # Température de surface (°C)
    "RH2M",               # Humidité relative à 2m (%)
    "QV2M",               # Humidité spécifique à 2m (g/kg)
    "PRECTOTCORR",        # Précipitations corrigées (mm/h)
    "PS",                 # Pression de surface (kPa)
    "WS2M",               # Vitesse du vent à 2m (m/s)
    "WD2M",               # Direction du vent à 2m (°)
    "WS10M",              # Vitesse du vent à 10m (m/s)
    "WD10M",              # Direction du vent à 10m (°)
    "WS50M",              # Vitesse du vent à 50m (m/s)
    "WD50M",              # Direction du vent à 50m (°)
    "ALLSKY_SFC_SW_DWN",  # Rayonnement solaire global (W/m²)
    "CLRSKY_SFC_SW_DWN",  # Rayonnement ciel clair (W/m²)
    "ALLSKY_SFC_LW_DWN",  # Rayonnement infrarouge descendant (W/m²)
    "CLOUD_AMT",          # Couverture nuageuse (%)
    "TOA_SW_DWN",         # Rayonnement solaire sommet atmosphère (W/m²)
    "EVPTRNS",            # Évapotranspiration (mm/h)
]

# Lot 2 (20 paramètres supplémentaires : composantes vent, sol, humidité du sol, neige, zénith)
PARAMS_BATCH_2 = [
    "T10M",               # Température à 10m (°C)
    "U2M",                # Vent zonal U à 2m (m/s)
    "V2M",                # Vent méridien V à 2m (m/s)
    "U10M",               # Vent zonal U à 10m (m/s)
    "V10M",               # Vent méridien V à 10m (m/s)
    "U50M",               # Vent zonal U à 50m (m/s)
    "V50M",               # Vent méridien V à 50m (m/s)
    "GWETTOP",            # Humidité couche supérieure du sol (0-5 cm)
    "GWETROOT",           # Humidité zone racinaire (0-100 cm)
    "GWETPROF",           # Humidité profil complet du sol
    "TSOIL1",             # Température du sol couche 1 (°C)
    "TSOIL2",             # Température du sol couche 2 (°C)
    "TSOIL3",             # Température du sol couche 3 (°C)
    "SLP",                # Pression au niveau de la mer (kPa)
    "PRECSNOLAND",        # Chutes de neige (mm/h)
    "FRSNO",              # Fraction couverte de neige
    "SNODP",              # Épaisseur de neige (m)
    "ALLSKY_KT",          # Indice de clarté atmosphérique
    "SZA",                # Angle zénithal solaire (°)
    "Z0M",                # Longueur de rugosité de surface (m)
]

ALL_WEATHER_PARAMS = PARAMS_BATCH_1 + PARAMS_BATCH_2


CITIES = {
    # --- Vos 40 villes ---
    "Casablanca": (33.57, -7.59), "Rabat": (34.02, -6.84),
    "Fes": (34.03, -5.00), "Marrakech": (31.63, -8.01),
    "Tanger": (35.76, -5.80), "Agadir": (30.42, -9.60),
    "Meknes": (33.89, -5.55), "Oujda": (34.68, -1.91),
    "Kenitra": (34.26, -6.58), "Tetouan": (35.57, -5.37),
    "Safi": (32.30, -9.24), "Mohammedia": (33.69, -7.38),
    "El Jadida": (33.23, -8.50), "Beni Mellal": (32.34, -6.36),
    "Nador": (35.17, -2.93), "Taza": (34.21, -4.01),
    "Khouribga": (32.88, -6.91), "Settat": (33.00, -7.62),
    "Larache": (35.19, -6.15), "Khemisset": (33.82, -6.07),
    "Guelmim": (28.99, -10.06), "Berrechid": (33.27, -7.59),
    "Ouarzazate": (30.92, -6.91), "Al Hoceima": (35.25, -3.94),
    "Errachidia": (31.93, -4.43), "Laayoune": (27.15, -13.20),
    "Dakhla": (23.68, -15.96), "Essaouira": (31.51, -9.77),
    "Ifrane": (33.53, -5.11), "Chefchaouen": (35.17, -5.27),
    "Taroudant": (30.47, -8.88), "Tiznit": (29.70, -9.73),
    "Berkane": (34.92, -2.32), "Ouezzane": (34.80, -5.58),
    "Azrou": (33.43, -5.22), "Midelt": (32.68, -4.74),
    "Zagora": (30.33, -5.84), "Tan-Tan": (28.44, -11.10),


}

START_YEAR = 2001  # Date la plus ancienne disponible en horaire sur NASA POWER
END_YEAR = 2025
OUTPUT_PATH = os.path.join("data","raw", "weather_morocco_hourly_2001_2025.csv")
CHECKPOINT_PATH = OUTPUT_PATH + ".done"


def request_batch(lat: float, lon: float, year: int, params_list: list[str]) -> dict:
    """Appelle l'API NASA POWER pour un lot de 20 paramètres avec réessais."""
    params = {
        "parameters": ",".join(params_list),
        "community": "AG",
        "longitude": lon,
        "latitude": lat,
        "start": f"{year}0101",
        "end": f"{year}1231",
        "format": "JSON",
    }
    for attempt in range(4):
        try:
            r = requests.get(API_URL, params=params, timeout=90)
            if r.status_code == 429:
                time.sleep(5 * (attempt + 1))
                continue
            r.raise_for_status()
            return r.json()["properties"]["parameter"]
        except requests.RequestException:
            if attempt == 3:
                raise
            time.sleep(3 * (attempt + 1))
    return {}


def fetch_city_year(city: str, lat: float, lon: float, year: int) -> list[dict]:
    """Fusionne les 2 lots (40 variables météo) pour une ville et une année."""
    p1 = request_batch(lat, lon, year, PARAMS_BATCH_1)
    p2 = request_batch(lat, lon, year, PARAMS_BATCH_2)
    merged = {**p1, **p2}

    rows = []
    for ymdh in sorted(merged["T2M"].keys()):
        # Ignorer uniquement si les variables principales (T2M, RH2M) sont manquantes
        if merged["T2M"][ymdh] <= -900 or merged["RH2M"][ymdh] <= -900:
            continue

        y, m, d, h = ymdh[:4], ymdh[4:6], ymdh[6:8], ymdh[8:10]
        row = {
            "city": city,
            "latitude": lat,
            "longitude": lon,
            "datetime": f"{y}-{m}-{d} {h}:00:00",
            "year": int(y),
            "month": int(m),
            "day": int(d),
            "hour": int(h),
        }
        for col in ALL_WEATHER_PARAMS:
            val = merged[col][ymdh]
            row[col] = "" if val <= -900 else round(val, 2)
        rows.append(row)
    return rows


def load_done() -> set[str]:
    if not os.path.exists(CHECKPOINT_PATH):
        return set()
    with open(CHECKPOINT_PATH, "r", encoding="utf-8") as f:
        return {line.strip() for line in f if line.strip()}


def main():
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    fieldnames = ["city", "latitude", "longitude", "datetime", "year", "month", "day", "hour"] + ALL_WEATHER_PARAMS
    done = load_done()
    file_exists = os.path.exists(OUTPUT_PATH) and os.path.getsize(OUTPUT_PATH) > 0

    with open(OUTPUT_PATH, mode="a", newline="", encoding="utf-8") as f_csv, \
         open(CHECKPOINT_PATH, mode="a", encoding="utf-8") as f_chk:
        writer = csv.DictWriter(f_csv, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()

# this is new line i changed to Complete from what i stopped into 60 CITIES AND skip the last 40 cities
        for city, (lat, lon) in list(CITIES.items())[:60]:
            # end here
            for year in range(START_YEAR, END_YEAR + 1):
                key = f"{city}|{year}"
                if key in done:
                    continue
                rows = fetch_city_year(city, lat, lon, year)
                writer.writerows(rows)
                f_csv.flush()
                f_chk.write(key + "\n")
                f_chk.flush()
                size_gb = os.path.getsize(OUTPUT_PATH) / (1024 ** 3)
                print(f"{city} {year} : +{len(rows)} lignes | Taille : {size_gb:.3f} Go")
                time.sleep(0.2)

    final_gb = os.path.getsize(OUTPUT_PATH) / (1024 ** 3)
    print(f"\nTerminé : {OUTPUT_PATH} ({final_gb:.2f} Go)")


if __name__ == "__main__":
    main()
