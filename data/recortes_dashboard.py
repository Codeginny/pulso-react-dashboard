"""
Recortes con zoom anotados del dashboard (docs/04-datos/dashboard.png).
Cada recorte agranda una zona y suma marcadores numerados con su etiqueta en una columna a la derecha.

Uso: data/.venv/bin/python data/recortes_dashboard.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent / "docs" / "04-datos"
FUENTE = Path.home() / ".local/share/fonts/Manrope-ExtraBold.ttf"
FONDO, MENTA, TINTA = "#0E0F11", "#2FD680", "#0E0F11"
ANCHO_IMG, COLUMNA, MARGEN = 1100, 560, 50

RECORTES = {
    "da-ingresos": ((0, 400, 1440, 985), [
        ((750, 560), "Noviembre de 2010 es el pico: el negocio vive de la temporada navideña"),
        ((843, 712), "En enero las ventas caen a la mitad: comparar contra el mes previo engaña"),
        ((1308, 623), "La media móvil muestra la tendencia sin el ruido de cada mes"),
    ]),
    "da-cancelaciones": ((1490, 400, 2320, 985), [
        ((1993, 500), "Enero de 2011: casi un cuarto de lo facturado volvió"),
        ((2290, 803), "En total se cancela el 7,5\u00a0%: los picos se concentran en pocos meses"),
    ]),
    "da-retencion": ((0, 990, 1260, 1565), [
        ((165, 1101), "La primera cohorte (dic 09) es la más fiel: la mitad sigue comprando un año después"),
        ((165, 1500), "Las cohortes nuevas retienen menos: nov 10 conserva el 18\u00a0% al mes siguiente"),
    ]),
    "da-segmentos": ((1330, 990, 2320, 1545), [
        ((2290, 1120), "Los Campeones dejan más de la mitad del dinero"),
        ((1760, 1224), "En riesgo: un 7\u00a0% de la facturación que todavía se puede recuperar"),
    ]),
}


def envolver(draw, texto, fuente, ancho):
    lineas, actual = [], ""
    for palabra in texto.split():
        prueba = f"{actual} {palabra}".strip()
        if draw.textlength(prueba, font=fuente) > ancho and actual:
            lineas.append(actual)
            actual = palabra
        else:
            actual = prueba
    return lineas + [actual]


def main():
    base = Image.open(RAIZ / "dashboard.png").convert("RGB")
    fuente = ImageFont.truetype(str(FUENTE), 30)
    fuente_num = ImageFont.truetype(str(FUENTE), 28)
    for nombre, ((x0, y0, x1, y1), notas) in RECORTES.items():
        zona = base.crop((x0, y0, x1, y1))
        k = ANCHO_IMG / zona.width
        zona = zona.resize((ANCHO_IMG, round(zona.height * k)), Image.LANCZOS)
        alto = max(zona.height, 120 + 190 * len(notas)) + 2 * MARGEN
        lienzo = Image.new("RGB", (MARGEN + ANCHO_IMG + 60 + COLUMNA + MARGEN, alto), FONDO)
        lienzo.paste(zona, (MARGEN, MARGEN))
        d = ImageDraw.Draw(lienzo)
        d.rounded_rectangle((MARGEN - 2, MARGEN - 2, MARGEN + ANCHO_IMG + 2, MARGEN + zona.height + 2), 18, outline="#24272D", width=3)
        cx = MARGEN + ANCHO_IMG + 60
        paso = (alto - 2 * MARGEN) / len(notas)
        for i, ((px, py), texto) in enumerate(notas, 1):
            lineas = envolver(d, texto, fuente, COLUMNA - 110)
            h = 40 * len(lineas) + 44
            ty = MARGEN + paso * (i - 1) + (paso - h) / 2
            d.rounded_rectangle((cx, ty, cx + COLUMNA, ty + h), 22, fill=MENTA)
            d.ellipse((cx + 22, ty + 22, cx + 70, ty + 70), fill=TINTA)
            d.text((cx + 46, ty + 46), str(i), font=fuente_num, fill=MENTA, anchor="mm")
            for j, l in enumerate(lineas):
                d.text((cx + 90, ty + 22 + 40 * j), l, font=fuente, fill=TINTA)
            ax, ay = MARGEN + (px - x0) * k, MARGEN + (py - y0) * k
            # Sin flechas: un marcador con el mismo número, así ninguna línea tapa datos
            d.ellipse((ax - 24, ay - 24, ax + 24, ay + 24), fill=MENTA, outline=TINTA, width=4)
            d.text((ax, ay), str(i), font=fuente_num, fill=TINTA, anchor="mm")
        lienzo.save(RAIZ / f"{nombre}.png")
        print(nombre)


if __name__ == "__main__":
    main()
