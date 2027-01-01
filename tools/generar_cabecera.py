"""Genera las cabeceras SVG del perfil (tema claro y oscuro).

Uso:  python tools/generar_cabecera.py

Cambia los textos o los colores de aquí abajo y vuelve a ejecutarlo.
No necesita instalar nada.
"""

from html import escape
from pathlib import Path

# --- EDITAR: textos -------------------------------------------------------
NOMBRE = "Sebastian Adrian Crăciun"
ALIAS = "ElCyberCurioso"
ROL = "Seguridad ofensiva y desarrollo"
# Se muestra a la derecha como volcado hexadecimal. Máximo 48 bytes.
LEMA = "Hack the planet, but patch your conscience."

# --- EDITAR: colores ------------------------------------------------------
TEMAS = {
    "dark": {
        "fondo": "#16181d", "borde": "#2f343d", "texto": "#f2f3f5",
        "suave": "#a3abb8", "tenue": "#7d8694",
        "acento": "#ff6b8b", "ascii": "#97cc70",
    },
    "light": {
        "fondo": "#ffffff", "borde": "#d1d9e0", "texto": "#1b1d22",
        "suave": "#515966", "tenue": "#6a7280",
        "acento": "#c2255c", "ascii": "#467322",
    },
}
# --------------------------------------------------------------------------

ANCHO, ALTO = 1200, 300
POR_FILA = 8
X_OFFSET, X_HEX, X_ASCII = 680, 786, 1046
PASO_HEX, PASO_ASCII, PASO_FILA = 31, 13, 31
RETARDO = 0.11  # segundos entre un byte y el siguiente


def celdas(lema: bytes) -> str:
    filas = -(-len(lema) // POR_FILA)
    y0 = ALTO / 2 - (filas - 1) * PASO_FILA / 2 + 6
    partes = []
    for i, byte in enumerate(lema):
        fila, col = divmod(i, POR_FILA)
        y = f"{y0 + fila * PASO_FILA:g}"
        if col == 0:
            partes.append(f'<text class="off" x="{X_OFFSET}" y="{y}">{i:08x}</text>')
        caracter = escape(chr(byte)) if 32 < byte < 127 else ("·" if byte != 32 else " ")
        retardo = f'style="animation-delay:{i * RETARDO:.2f}s"'
        partes.append(
            f'<text class="hex" {retardo} x="{X_HEX + col * PASO_HEX}" y="{y}">{byte:02x}</text>'
        )
        if caracter != " ":
            partes.append(
                f'<text class="asc" {retardo} x="{X_ASCII + col * PASO_ASCII}" y="{y}">{caracter}</text>'
            )
    return "\n  ".join(partes)


def cabecera(t: dict) -> str:
    lema = LEMA.encode("utf-8")
    if len(lema) > 48:
        raise SystemExit(f"El lema ocupa {len(lema)} bytes y el máximo es 48.")
    ciclo = len(lema) * RETARDO + 4
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ANCHO} {ALTO}" role="img" aria-label="{escape(f'{NOMBRE} ({ALIAS}). {ROL}. {LEMA}')}">
  <style>
    text {{ font-family: "Segoe UI", -apple-system, "Noto Sans", Helvetica, Arial, sans-serif; }}
    .alias {{ font-size: 62px; font-weight: 700; letter-spacing: -1.5px; fill: {t['texto']}; }}
    .nombre {{ font-size: 28px; fill: {t['suave']}; }}
    .rol {{ font-size: 28px; font-weight: 600; fill: {t['acento']}; }}
    .off, .hex, .asc {{ font-family: ui-monospace, "Cascadia Mono", Consolas, "SF Mono", Menlo, monospace; font-size: 19px; }}
    .off, .hex {{ fill: {t['tenue']}; }}
    .asc {{ fill: {t['ascii']}; }}
    .hex {{ animation: leer-hex {ciclo:.2f}s linear infinite; }}
    .asc {{ animation: leer-asc {ciclo:.2f}s linear infinite; }}
    @keyframes leer-hex {{ 1%, 5% {{ fill: {t['acento']}; }} 10%, 100% {{ fill: {t['tenue']}; }} }}
    @keyframes leer-asc {{ 1%, 5% {{ fill: {t['acento']}; }} 10%, 100% {{ fill: {t['ascii']}; }} }}
    @media (prefers-reduced-motion: reduce) {{ .hex, .asc {{ animation: none; }} }}
  </style>
  <rect x="1" y="1" width="{ANCHO - 2}" height="{ALTO - 2}" rx="12" fill="{t['fondo']}" stroke="{t['borde']}" stroke-width="2"/>
  <text class="alias" x="52" y="140">{escape(ALIAS)}</text>
  <text class="nombre" x="55" y="186">{escape(NOMBRE)}</text>
  <text class="rol" x="55" y="226">{escape(ROL)}</text>
  {celdas(lema)}
</svg>
"""


if __name__ == "__main__":
    destino = Path(__file__).resolve().parent.parent / "assets"
    destino.mkdir(exist_ok=True)
    for tema, colores in TEMAS.items():
        ruta = destino / f"header-{tema}.svg"
        ruta.write_text(cabecera(colores), encoding="utf-8", newline="\n")
        print(f"Generado {ruta}")
