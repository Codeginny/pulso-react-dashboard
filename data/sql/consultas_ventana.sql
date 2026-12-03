-- Consultas de análisis sobre pulso.db (SQLite 3.25+), con funciones de ventana.
-- Datos: Online Retail II (UCI Machine Learning Repository, CC BY 4.0).
-- Se corren con:  sqlite3 data/pulso.db < data/sql/consultas_ventana.sql

-- 1. Crecimiento mes contra mes con LAG.
--    LAG trae los ingresos del mes anterior a la misma fila; NULLIF evita dividir por cero.
SELECT mes,
       ROUND(ingresos)                                     AS ingresos,
       ROUND(LAG(ingresos) OVER (ORDER BY mes))            AS mes_anterior,
       ROUND(100.0 * (ingresos - LAG(ingresos) OVER (ORDER BY mes))
             / NULLIF(LAG(ingresos) OVER (ORDER BY mes), 0), 1) AS variacion_pct
FROM serie_mensual
WHERE region = 'TODAS'
ORDER BY mes;

-- 2. Crecimiento interanual: LAG con desplazamiento 12 compara cada mes con el mismo mes del año anterior.
SELECT mes,
       ROUND(ingresos)                                         AS ingresos,
       ROUND(LAG(ingresos, 12) OVER (ORDER BY mes))            AS mismo_mes_anio_anterior,
       ROUND(100.0 * (ingresos / LAG(ingresos, 12) OVER (ORDER BY mes) - 1), 1) AS interanual_pct
FROM serie_mensual
WHERE region = 'TODAS'
ORDER BY mes;

-- 3. Top 3 clientes por facturación dentro de cada país con ROW_NUMBER.
--    PARTITION BY reinicia la numeración en cada país; se filtra afuera porque WHERE no ve la ventana.
SELECT pais, id, ROUND(monetario) AS facturacion, puesto
FROM (
  SELECT pais, id, monetario,
         ROW_NUMBER() OVER (PARTITION BY pais ORDER BY monetario DESC) AS puesto
  FROM clientes
)
WHERE puesto <= 3
  AND pais IN ('Reino Unido', 'Alemania', 'Francia', 'Países Bajos')
ORDER BY pais, puesto;

-- 4. Media móvil de 3 meses y acumulado del año: suavizan la estacionalidad navideña.
SELECT mes,
       ROUND(ingresos) AS ingresos,
       ROUND(AVG(ingresos) OVER (ORDER BY mes ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)) AS media_movil_3m,
       ROUND(SUM(ingresos) OVER (PARTITION BY substr(mes, 1, 4) ORDER BY mes))            AS acumulado_anio
FROM serie_mensual
WHERE region = 'TODAS'
ORDER BY mes;

-- 5. Retención por cohorte: cada mes se divide por el tamaño del mes 0 de su cohorte.
--    FIRST_VALUE toma el mes 0 sin un self-join.
SELECT cohorte, indice AS meses_despues, clientes,
       ROUND(100.0 * clientes / FIRST_VALUE(clientes) OVER (PARTITION BY cohorte ORDER BY indice), 1) AS retencion_pct
FROM cohortes
WHERE region = 'TODAS' AND indice <= 6 AND cohorte BETWEEN '2010-01' AND '2010-03'
ORDER BY cohorte, indice;

-- 6. Peso de cada segmento RFM y ranking de ticket promedio con RANK y participación sobre el total.
SELECT segmento,
       COUNT(*)                                                    AS clientes,
       ROUND(SUM(monetario))                                       AS facturacion,
       ROUND(100.0 * SUM(monetario) / SUM(SUM(monetario)) OVER (), 1) AS participacion_pct,
       RANK() OVER (ORDER BY AVG(ticket_promedio) DESC)            AS ranking_ticket
FROM clientes
WHERE region = 'REINO_UNIDO' OR region = 'INTERNACIONAL'
GROUP BY segmento
ORDER BY facturacion DESC;
