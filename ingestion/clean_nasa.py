import os
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw", "weather_morocco_hourly_2001_2025.csv")
OUT = os.path.join(ROOT, "data", "clean")



MAP = {
    "T2M": ("temperature_2m", 1),
    "RH2M": ("relative_humidity_2m", 1),
    "PS": ("surface_pressure", 10),
    "WS10M": ("wind_speed_10m", 3.6),
    "PRECTOTCORR": ("precipitation", 1),
    "CLOUD_AMT": ("cloud_cover", 1),
    "WD10M": ("wind_direction_10m", 1),
    "ALLSKY_SFC_SW_DWN": ("shortwave_radiation", 1),
    "T2MDEW": ("dew_point_2m", 1),
}
TIME = ["year", "month", "day", "hour"]


df = pd.read_csv(RAW, usecols=["city"] + TIME + list(MAP),
                 dtype={"city": "category", **{c: "float32" for c in MAP}})


df = df[df["city"] != "Tan-Tan"]
df = df.drop_duplicates(subset=["city"] + TIME)


years = df.groupby("city", observed=True)["year"].nunique()
print("removed (missing years):", list(years[years != 25].index))
df = df[df["city"].isin(years[years == 25].index)]


full = pd.date_range("2001-01-01", "2025-12-31 23:00", freq="h")
os.makedirs(OUT, exist_ok=True)
for city, g in df.groupby("city", observed=True):
    g = g.set_index(pd.to_datetime(g[TIME])).reindex(full)
    out = pd.DataFrame({"time": full.strftime("%Y-%m-%dT%H:%M")})
    for nasa, (name, k) in MAP.items():
        out[name] = (g[nasa].astype("float64").to_numpy() * k).round(2)
    out["city"] = city
    out.to_csv(os.path.join(OUT, city.replace(" ", "_") + ".csv"),
               index=False, lineterminator="\n")
    print(city, len(out), "rows | missing temperature:", int(out["temperature_2m"].isna().sum()))