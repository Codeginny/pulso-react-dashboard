# Datos

`pulso.db` ya está en el repo; sólo hace falta esto si querés regenerarla.

1. Descargá *Online Retail II* del [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/502/online+retail+ii)
   y exportá las dos hojas del Excel a un único `online_retail_II.csv` (o usá la versión CSV de Kaggle).
2. Guardalo en `data/raw/online_retail_II.csv` (la carpeta está en `.gitignore`).
3. Corré:

```bash
python3 -m venv data/.venv
data/.venv/bin/pip install pandas matplotlib
data/.venv/bin/python data/pipeline.py            # genera pulso.db
data/.venv/bin/python data/powerbi/exportar.py    # CSV para Power BI
data/.venv/bin/python data/graficos.py            # gráficos de docs/04-datos
```

Las decisiones de limpieza y modelado están en [docs/04-datos](../docs/04-datos/README.md).

## Análisis
- [`notebooks/analisis_online_retail.ipynb`](notebooks/analisis_online_retail.ipynb): exploración con Pandas, ya ejecutada (calidad del dato, estacionalidad, cancelaciones, Pareto y cohortes).
- [`dashboard.py`](dashboard.py) y [`recortes_dashboard.py`](recortes_dashboard.py): dashboard oscuro hecho con matplotlib (`docs/04-datos/dashboard.png`) y sus recortes anotados.
- [`sql/consultas_ventana.sql`](sql/consultas_ventana.sql): seis consultas comentadas con `LAG`, `ROW_NUMBER`, `FIRST_VALUE`, `RANK` y medias móviles. `sqlite3 data/pulso.db < data/sql/consultas_ventana.sql`
- [`powerbi/`](powerbi/README.md): modelo en estrella y medidas DAX para Power BI Desktop o Looker Studio.

Fuente: Chen, D. (2019). *Online Retail II*. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D · CC BY 4.0.
