"""
Dashboard de análisis de Pulso, hecho con matplotlib sobre Online Retail II.

Una sola imagen con KPIs, ingresos y media móvil, cancelaciones, retención
por cohorte y peso de cada segmento RFM. Mismos datos y mismo modelo que
data/powerbi/, pero dibujado en Python.

Uso: data/.venv/bin/python data/dashboard.py
Salida: docs/04-datos/dashboard.png
"""
from pathlib import Path
import sqlite3

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap

RAIZ = Path(__file__).resolve().parent
SALIDA = RAIZ.parent / "docs" / "04-datos" / "dashboard.png"

# Paleta de Pulso: grafito frío y un único verde menta; ámbar sólo para lo que pide atención
FONDO, PANEL, BORDE = "#0E0F11", "#16181C", "#24272D"
TEXTO, SUAVE = "#F4F5F7", "#8A8F98"
MENTA, MENTA_SUAVE, AMBAR = "#2FD680", "#C9F7DA", "#F5B83D"

for f in font_manager.findSystemFonts():
    if "Manrope" in f:
        font_manager.fontManager.addfont(f)
plt.rcParams.update({
    "font.family": "Manrope", "text.color": TEXTO, "axes.labelcolor": SUAVE,
    "xtick.color": SUAVE, "ytick.color": SUAVE, "axes.edgecolor": BORDE,
    "axes.facecolor": PANEL, "figure.facecolor": FONDO, "font.size": 11,
})


def cargar():
    d = pd.read_csv(RAIZ / "raw" / "online_retail_II.csv", dtype={"Invoice": str, "StockCode": str},
                    parse_dates=["InvoiceDate"]).drop_duplicates()
    d = d[d.InvoiceDate < "2011-12-01"]
    d["importe"] = d.Quantity * d.Price
    d["mes"] = d.InvoiceDate.dt.to_period("M")
    ventas = d.dropna(subset=["Customer ID"]).query("Price > 0 and Quantity > 0")
    ventas = ventas[~ventas.Invoice.str.startswith("C")]
    cancel = d[d.Invoice.str.startswith("C")]
    return ventas, cancel


MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def etiqueta(p):
    return f"{MESES[p.month - 1]} {p.year % 100:02d}"


def panel(ax, titulo, subtitulo):
    ax.set_facecolor(PANEL)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    ax.set_title(titulo, loc="left", fontsize=15, fontweight="semibold", pad=30, color=TEXTO)
    ax.text(0, 1.04, subtitulo, transform=ax.transAxes, fontsize=10.5, color=SUAVE)


def main():
    ventas, cancel = cargar()
    mensual = ventas.groupby("mes").importe.sum()
    tasa = (-cancel.groupby("mes").importe.sum() / mensual) * 100
    tasa_total = -cancel.importe.sum() / mensual.sum() * 100
    por_cliente = ventas.groupby("Customer ID").importe.sum().sort_values(ascending=False)
    top20 = por_cliente.iloc[: len(por_cliente) // 5].sum() / por_cliente.sum()

    primera = ventas.groupby("Customer ID").mes.min().rename("cohorte")
    v = ventas.join(primera, on="Customer ID")
    v["i"] = (v.mes - v.cohorte).apply(lambda x: x.n)
    m = v.groupby(["cohorte", "i"])["Customer ID"].nunique().unstack()
    ret = (m.div(m[0], axis=0) * 100).iloc[:12, :12]

    db = sqlite3.connect(RAIZ / "pulso.db")
    seg = pd.read_sql("select segmento, sum(monetario) f from clientes group by segmento order by f", db)
    seg["pct"] = seg.f / seg.f.sum() * 100

    fig = plt.figure(figsize=(16, 10.8), dpi=150)
    fig.text(0.04, 0.955, "Pulso · Ventas y clientes", fontsize=26, fontweight="heavy")
    fig.text(0.04, 0.925, "Online Retail II · 24 meses cerrados (dic. 2009 – nov. 2011) · 762.398 líneas limpias · GBP",
             fontsize=12, color=SUAVE)
    fig.text(0.96, 0.955, "datos reales", fontsize=12, color=MENTA, ha="right")

    kpis = [(f"£ {mensual.sum()/1e6:,.1f} M".replace(".", ","), "ingresos en 24 meses", MENTA),
            (f"{tasa_total:.1f} %".replace(".", ","), "de lo facturado se cancela", AMBAR),
            (f"{top20:.0%}".replace("%", " %"), "lo genera el 20 % de los clientes", MENTA),
            (f"{ret[1].mean():.0f} %", "de los nuevos vuelve al mes siguiente", AMBAR)]
    for k, (valor, texto, color) in enumerate(kpis):
        ax = fig.add_axes([0.04 + k * 0.235, 0.775, 0.215, 0.115])
        ax.set_facecolor(PANEL); ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_color(BORDE)
        ax.add_patch(plt.Rectangle((0, 0), 0.012, 1, transform=ax.transAxes, color=color))
        ax.text(0.07, 0.55, valor, fontsize=30, fontweight="heavy", transform=ax.transAxes, va="center")
        ax.text(0.07, 0.2, texto, fontsize=11.5, color=SUAVE, transform=ax.transAxes)

    # Ingresos mensuales con media móvil
    ax = fig.add_axes([0.04, 0.42, 0.56, 0.27])
    panel(ax, "Ingresos mensuales", "Barras: cada mes · línea: media móvil de 3 meses")
    x = np.arange(len(mensual))
    ax.bar(x, mensual / 1e3, color=MENTA, alpha=0.28, width=0.72)
    ax.plot(x, mensual.rolling(3).mean() / 1e3, color=MENTA, lw=3)
    ax.set_xticks(x[::3], [etiqueta(p) for p in mensual.index[::3]])
    ax.yaxis.set_major_formatter(lambda y, _: f"£{y:,.0f}k")
    ax.grid(axis="y", color=BORDE, lw=0.8); ax.set_axisbelow(True)
    pico = mensual.values.argmax()
    ax.annotate("Temporada navideña", (pico, mensual.iloc[pico] / 1e3), xytext=(pico - 8.5, mensual.iloc[pico] / 1e3 * 0.98),
                color=MENTA_SUAVE, fontsize=11, arrowprops=dict(arrowstyle="-", color=MENTA_SUAVE, lw=1))

    # Cancelaciones
    ax = fig.add_axes([0.66, 0.42, 0.30, 0.27])
    panel(ax, "Cancelaciones", f"% devuelto por mes · línea: total {tasa_total:.1f} % · ámbar: más del 10 %".replace(".", ",", 1))
    ax.bar(np.arange(len(tasa)), tasa.values, color=[AMBAR if t > 10 else "#4A4F58" for t in tasa.values], width=0.7)
    ax.axhline(tasa_total, color=SUAVE, ls="--", lw=1)
    ax.set_xticks(np.arange(len(tasa))[::6], [etiqueta(p) for p in tasa.index[::6]])
    ax.yaxis.set_major_formatter(lambda y, _: f"{y:.0f} %")
    ax.grid(axis="y", color=BORDE, lw=0.8); ax.set_axisbelow(True)

    # Retención por cohorte
    ax = fig.add_axes([0.04, 0.06, 0.48, 0.27])
    panel(ax, "Retención por cohorte", "% de cada cohorte que vuelve a comprar en los meses siguientes a su primera compra")
    cmap = LinearSegmentedColormap.from_list("pulso", [PANEL, "#1C5E3E", MENTA])
    ax.imshow(np.where(np.arange(ret.shape[1]) == 0, np.nan, ret.values), cmap=cmap, vmin=0, vmax=45, aspect="auto")
    for (i, j), val in np.ndenumerate(ret.values):
        if j == 0:
            ax.text(j, i, "100", ha="center", va="center", fontsize=8, color=SUAVE)
        elif not np.isnan(val):
            ax.text(j, i, f"{val:.0f}", ha="center", va="center", fontsize=8, color=FONDO if val > 30 else SUAVE)
    ax.set_yticks(range(len(ret)), [etiqueta(p) for p in ret.index], fontsize=9)
    ax.set_xticks(range(0, 12, 2), [f"mes {k}" for k in range(0, 12, 2)])

    # Segmentos
    ax = fig.add_axes([0.66, 0.06, 0.30, 0.27])
    panel(ax, "Valor por segmento RFM", "% de la facturación histórica")
    colores = [MENTA if s == "Campeones" else (AMBAR if s == "En riesgo" else "#4A4F58") for s in seg.segmento]
    ax.barh(seg.segmento, seg.pct, color=colores, height=0.62)
    for i, p in enumerate(seg.pct):
        ax.text(p + 1, i, f"{p:.0f} %", va="center", fontsize=10.5, color=TEXTO)
    ax.set_xticks([]); ax.set_xlim(0, seg.pct.max() * 1.18)

    fig.text(0.04, 0.008, "Fuente: Chen, D. (2019). Online Retail II. UCI Machine Learning Repository · CC BY 4.0 · Hecho con Python, Pandas y matplotlib",
             fontsize=9.5, color=SUAVE)
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(SALIDA, facecolor=FONDO)
    print(SALIDA)


if __name__ == "__main__":
    main()
