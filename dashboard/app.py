import os
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

D = os.path.expanduser("~/dashboard_data/")
ORDER = ["Persistence", "LinearRegression", "RandomForest", "GBT", "RF_full", "GBT_full"]


P = ["#7A2E1E", "#C24D33", "#FF7A59", "#FFA98A", "#FFD6C2", "#FFF4EF"]
BG, CARD, GRID = "#140907", "#2B120C", "#4A2418"
SCALE = [CARD, P[0], P[1], P[2], P[3], P[4]]
COLORS = [P[2], P[4], P[3], P[1], P[5], "#E8956F", "#FFC0A0", "#B85C45"]


XY = {"Casablanca": (33.57, -7.59), "Rabat": (34.02, -6.84), "Fes": (34.03, -5.00),
      "Marrakech": (31.63, -8.01), "Tanger": (35.76, -5.80), "Agadir": (30.42, -9.60),
      "Meknes": (33.89, -5.55), "Oujda": (34.68, -1.91), "Kenitra": (34.26, -6.58),
      "Tetouan": (35.57, -5.37), "Safi": (32.30, -9.24), "Mohammedia": (33.69, -7.38),
      "El Jadida": (33.23, -8.50), "Beni Mellal": (32.34, -6.36), "Nador": (35.17, -2.93),
      "Taza": (34.21, -4.01), "Khouribga": (32.88, -6.91), "Settat": (33.00, -7.62),
      "Larache": (35.19, -6.15), "Khemisset": (33.82, -6.07), "Guelmim": (28.99, -10.06),
      "Berrechid": (33.27, -7.59), "Ouarzazate": (30.92, -6.91), "Al Hoceima": (35.25, -3.94),
      "Errachidia": (31.93, -4.43), "Laayoune": (27.15, -13.20), "Dakhla": (23.68, -15.96),
      "Essaouira": (31.51, -9.77), "Ifrane": (33.53, -5.11), "Chefchaouen": (35.17, -5.27),
      "Taroudant": (30.47, -8.88), "Tiznit": (29.70, -9.73), "Berkane": (34.92, -2.32),
      "Ouezzane": (34.80, -5.58), "Azrou": (33.43, -5.22), "Midelt": (32.68, -4.74),
      "Zagora": (30.33, -5.84), "Tan-Tan": (28.44, -11.10), "Smara": (26.74, -11.67),
      "Sefrou": (33.83, -4.83)}

px.defaults.template = "plotly_dark"
px.defaults.color_discrete_sequence = COLORS
px.defaults.color_continuous_scale = SCALE

st.set_page_config(page_title="Morocco weather", page_icon="🌦️", layout="wide")
st.markdown(f"""
<style>
.hero {{background: linear-gradient(120deg, {P[0]}, {P[1]} 55%, {P[2]}); padding: 26px 32px;
        border-radius: 22px; margin-bottom: 18px;}}
.hero h1 {{color: {P[5]}; margin: 0; font-size: 2rem;}}
.hero p {{color: {P[4]}; margin: 6px 0 0 0;}}
div[data-testid="stMetric"] {{background: {CARD}; border: 1px solid {P[0]}; border-radius: 18px; padding: 14px 18px;}}
.stTabs [data-baseweb="tab"] {{font-weight: 600;}}
</style>
<div class="hero"><h1>Morocco weather</h1>
<p>Climate trends and next-hour temperature forecast, Hadoop + Spark pipeline</p></div>
""", unsafe_allow_html=True)


@st.cache_data
def _read(name, mtime, **kw):
    return pd.read_csv(D + name, **kw)


def load(name, **kw):
    """Read a CSV; the cache is renewed when the file changes on disk."""
    return _read(name, os.path.getmtime(D + name), **kw)


def naive(col):
    """Timestamps without time zone (Spark CSV files carry a trailing Z)."""
    t = pd.to_datetime(col)
    return t.dt.tz_localize(None) if t.dt.tz is not None else t


def style(fig, h=380):
    """Apply the Peach Sorbet look to a Plotly figure."""
    fig.update_layout(template="plotly_dark", height=h, paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(255,255,255,0.03)", font=dict(color=P[5]), colorway=COLORS,
                      margin=dict(l=10, r=10, t=50, b=10), legend=dict(bgcolor="rgba(0,0,0,0)"))
    fig.update_xaxes(gridcolor=GRID)
    fig.update_yaxes(gridcolor=GRID)
    return fig


def show(col, fig, h=380):
    col.plotly_chart(style(fig, h), width="stretch")


tab1, tab2, tab3 = st.tabs(["Climate trends", "Models", "Real vs predicted"])


with tab1:
    if not os.path.exists(D + "year.tsv"):
        st.info("year.tsv not found: needs the MapReduce output (getmerge of /meteo/output/mr/year).")
    else:
        cols = ["city", "year", "hours", "t_avg", "t_min", "t_max",
                "h_avg", "h_min", "h_max", "p_total", "p_max"]
        y = load("year.tsv", sep="\t", header=None, names=cols, na_values="\\N")
        k1, k2, k3 = st.columns(3)
        k1.metric("Cities", y["city"].nunique())
        k2.metric("Years", f"{y['year'].min()} - {y['year'].max()}")
        k3.metric("Hourly records", f"{int(y['hours'].sum()):,}")
        if y["city"].nunique() == 1:
            st.warning("year.tsv has only one city: MapReduce was run on the old data. "
                       "It must be run again on /meteo/clean/weather (all cities).")
        st.caption("Note: nearby cities can fall in the same NASA grid cell and then have identical or "
                   "time-shifted series (e.g. Casablanca, Berrechid, Mohammedia; Ifrane, Azrou).")
        all_cities = sorted(y["city"].unique())
        cities = st.multiselect("Cities", all_cities, default=all_cities[:4])
        d = y[y["city"].isin(cities)]
        c1, c2 = st.columns(2)
        show(c1, px.line(d, x="year", y="t_avg", color="city", markers=True,
                         title="Average temperature per year (°C)"))
        show(c2, px.box(d, x="city", y="h_avg", color="city", points="all",
                        title="Spread of yearly average humidity (%)"))
        show(st, px.bar(d, x="year", y="p_total", color="city", barmode="group",
                        title="Total precipitation per year (mm)"))
        heat = y.pivot(index="city", columns="year", values="t_avg")
        show(st, px.imshow(heat, color_continuous_scale=SCALE, aspect="auto",
                           title="Average temperature, all cities and years (°C)"),
             h=max(380, 22 * len(heat)))
        slope = pd.DataFrame([{"city": c, "slope": np.polyfit(g["year"], g["t_avg"], 1)[0] * 10}
                              for c, g in y.dropna(subset=["t_avg"]).groupby("city") if len(g) > 1])
        if not slope.empty:
            c3, c4 = st.columns(2)
            show(c3, px.bar(slope.sort_values("slope"), x="slope", y="city", orientation="h",
                            color="slope", color_continuous_scale=SCALE,
                            title="Temperature trend (°C per decade)"),
                 h=max(380, 20 * len(slope)))
            slope["lat"] = slope["city"].map(lambda c: XY.get(c, (np.nan, np.nan))[0])
            slope["lon"] = slope["city"].map(lambda c: XY.get(c, (np.nan, np.nan))[1])
            fig = px.scatter_geo(slope.dropna(), lat="lat", lon="lon", color="slope", hover_name="city",
                                 color_continuous_scale=SCALE, scope="africa",
                                 title="Map: temperature trend (°C per decade)")
            fig.update_traces(marker=dict(size=14, line=dict(width=1, color=P[5])))
            fig.update_geos(fitbounds="locations", showland=True, landcolor=CARD, showcountries=True,
                            countrycolor=P[2], bgcolor="rgba(0,0,0,0)")
            show(c4, fig, h=max(380, 20 * len(slope)))


with tab2:
    m = pd.concat([load("metrics.csv"), load("metrics_full.csv")]).set_index("model").loc[ORDER].reset_index()
    best = m[m["model"] != "Persistence"].sort_values("rmse").iloc[0]
    base = m[m["model"] == "Persistence"].iloc[0]
    k1, k2, k3 = st.columns(3)
    k1.metric("Best model", best["model"])
    k2.metric("Best RMSE (°C)", f"{best['rmse']:.3f}")
    k3.metric("RMSE reduction vs persistence", f"{1 - best['rmse'] / base['rmse']:.0%}")
    st.caption("Test period 2021-2025. train_fraction = share of the 2001-2020 training set used.")
    st.dataframe(m.style.format({"train_fraction": "{:.0%}", "train_seconds": "{:.0f}",
                                 "r2": "{:.4f}", "mae": "{:.3f}", "rmse": "{:.3f}"}),
                 width="stretch")
    c1, c2 = st.columns(2)
    show(c1, px.bar(m.melt(id_vars="model", value_vars=["mae", "rmse"]), x="model", y="value",
                    color="variable", barmode="group", title="MAE and RMSE per model (°C)"))
    show(c2, px.scatter(m[m["model"] != "Persistence"], x="train_seconds", y="rmse", text="model",
                        log_x=True, title="Training time (s, log) vs RMSE (°C)")
         .update_traces(marker=dict(size=16), textposition="top center"))
    bc = load("by_city_all.csv")
    c3, c4 = st.columns(2)
    show(c3, px.box(bc, x="model", y="rmse", color="model", points="all", category_orders={"model": ORDER},
                    title="RMSE across cities, per model (°C)"))
    heat = bc.pivot(index="city", columns="model", values="rmse")
    heat = heat[[o for o in ORDER if o in heat.columns]]
    show(c4, px.imshow(heat, color_continuous_scale=SCALE, aspect="auto",
                       title="RMSE per city and model (°C)"), h=max(380, 18 * len(heat)))
    if os.path.exists(D + "metrics_2026.csv"):
        m26 = load("metrics_2026.csv")
        st.subheader("Out-of-sample check on 2026 (never used for training or evaluation)")
        st.dataframe(m26.style.format({"r2": "{:.4f}", "mae": "{:.3f}", "rmse": "{:.3f}"}), width="stretch")
        show(st, px.bar(m26.melt(id_vars="model", value_vars=["mae", "rmse"]), x="model", y="value",
                        color="variable", barmode="group", title="2026: MAE and RMSE per model (°C)"))
    imp = load("importances.csv")
    model = st.selectbox("Feature importance of (models trained on 10%)", sorted(imp["model"].unique()))
    top = imp[imp["model"] == model].sort_values("importance").tail(15)
    show(st, px.bar(top, x="importance", y="feature", orientation="h", title=f"Top features, {model}"))


with tab3:
    src = "predictions_2026.csv" if os.path.exists(D + "predictions_2026.csv") else "predictions_all.csv"
    p = load(src)
    p["time"] = naive(p["time"])
    cmin, cmax = p["time"].min().date(), p["time"].max().date()
    if src == "predictions_2026.csv":
        st.caption("Data of 2026: downloaded after training and never used by the models.")
    else:
        st.caption("Last 14 days of the 2021-2025 test set.")
    c1, c2, c3 = st.columns(3)
    city = c1.selectbox("City", sorted(p["city"].unique()))
    pick = c2.multiselect("Models", ORDER, default=["LinearRegression"])
    days = c3.slider("Days shown", 3, 30, min(14, (cmax - cmin).days + 1))
    start = st.date_input("First day shown", value=max(cmin, cmax - pd.Timedelta(days=days - 1)),
                          min_value=cmin, max_value=cmax)
    all_c = p[p["city"] == city].sort_values("time")
    d = all_c[(all_c["time"] >= pd.Timestamp(start)) & (all_c["time"] < pd.Timestamp(start) + pd.Timedelta(days=days))]
    if d.empty:
        st.warning("No data for this period.")
    else:
        fig = go.Figure(go.Scatter(x=d["time"], y=d["actual"], name="Actual", line=dict(color=P[5], width=3)))
        LINES = [P[2], "#F2B134", "#3FB6A8", P[1], "#9B6BFF"]
        for i, n in enumerate(pick):
            fig.add_trace(go.Scatter(x=d["time"], y=d[n], name=n, line=dict(color=LINES[i % 5], width=2, dash="dot")))
        fig.update_layout(title=f"{city}: next-hour temperature (°C)")
        show(st, fig)
        if pick:
            n = pick[0]
            c4, c5 = st.columns(2)
            sc = px.scatter(d, x="actual", y=n, title=f"Actual vs predicted ({n})")
            lo, hi = float(d["actual"].min()), float(d["actual"].max())
            sc.add_shape(type="line", x0=lo, y0=lo, x1=hi, y1=hi, line=dict(color=P[5], dash="dash"))
            show(c4, sc)
            err = (d[n] - d["actual"]).rename("error")
            show(c5, px.histogram(err, nbins=30, title=f"Prediction error distribution ({n}, °C)"))

    st.subheader("Predict one hour")
    st.caption("The model sees only the data up to the chosen hour and predicts the temperature of the NEXT hour. "
               "The real value is then shown for comparison.")
    b1, b2, b3 = st.columns(3)
    default_day = min(max(pd.Timestamp("2026-06-15").date(), cmin), cmax)
    day = b1.date_input("Day", value=default_day, min_value=cmin, max_value=cmax, key="pday")
    hrs = sorted(all_c[all_c["time"].dt.date == day]["time"].dt.hour.unique().tolist())
    hour = b2.selectbox("Hour", hrs if hrs else [0], key="phour")
    msel = b3.selectbox("Model", ORDER[1:], key="one")
    if st.button("Predict the next hour"):
        sel = all_c[(all_c["time"].dt.date == day) & (all_c["time"].dt.hour == hour)]
        if sel.empty:
            st.warning("No data for this hour.")
        else:
            r = sel.iloc[0]
            t_now = r["time"].strftime("%Y-%m-%d %H:00")
            t_next = (r["time"] + pd.Timedelta(hours=1)).strftime("%Y-%m-%d %H:00")
            st.write(f"**{city}**: prediction made at {t_now} for {t_next}")
            r1, r2, r3, r4 = st.columns(4)
            r1.metric("Temperature now", f"{r['Persistence']:.1f} °C")
            r2.metric(f"Predicted ({msel})", f"{r[msel]:.1f} °C")
            r3.metric("Actual next hour", f"{r['actual']:.1f} °C")
            r4.metric("Error", f"{r[msel] - r['actual']:+.2f} °C")
