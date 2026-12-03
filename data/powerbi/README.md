# Modelo para Power BI (y Looker Studio)

Power BI Desktop sólo corre en Windows, así que el modelo se deja listo para abrirlo ahí en cinco minutos. Mientras tanto, los mismos CSV sirven en Looker Studio, que es web.

## Tablas (`csv/`, generadas con `exportar.py`)
| Tabla | Grano | Rol |
|---|---|---|
| `dim_fecha` | un mes | Dimensión de fechas (marcar como tabla de fechas sobre `fecha`) |
| `hecho_mensual` | mes × región | Ingresos, pedidos, clientes, clientes nuevos, unidades |
| `dim_cliente` | un cliente | RFM, segmento, país, primera y última compra |
| `hecho_cohorte` | cohorte × meses desde el alta | Clientes activos para la matriz de retención |

Relaciones: `dim_fecha[fecha]` 1 → * `hecho_mensual[fecha]` (esquema estrella). `dim_cliente` y `hecho_cohorte` quedan sueltas: se filtran por sus propias columnas.

## Pasos en Power BI Desktop
1. *Obtener datos → Texto/CSV*, cargar los cuatro archivos (configuración regional: Inglés, para el punto decimal).
2. En *Modelo*, crear la relación de arriba y marcar `dim_fecha` como tabla de fechas.
3. *Nueva medida* y pegar cada bloque de [`medidas.dax`](medidas.dax) (ingresos, interanual con `DATEADD`, acumulado con `TOTALYTD`, participación por segmento, valor en riesgo, retención).
4. Páginas sugeridas: Resumen (tarjetas + línea mensual con interanual), Clientes (matriz por segmento) y Retención (matriz cohorte × mes con formato condicional).

## Alternativa sin Windows: Looker Studio
1. Subir los CSV a una hoja de Google Sheets (una pestaña por tabla) o directo como *Carga de archivos*.
2. Combinar `hecho_mensual` con `dim_fecha` por `fecha` (*Combinar datos*).
3. Las medidas DAX se traducen a campos calculados: `SUM(ingresos)/SUM(pedidos)` para el ticket, y la comparación interanual con la opción *Comparar con: año anterior* del gráfico.
