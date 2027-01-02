#!/usr/bin/env python3
"""LA WEB DE LA BIBLIOTECA de Sumanautas → https://mizen87.github.io/sumanautas-libros/ (publicidad del juego).

[19-oct-2026, el dueño: «una página web con todos los cuentos que hay en el juego; así sería publicidad, con mis enlaces al
juego y a mi página web»]. Lee catalogo.json y cada libros/<id>/libro.json y escribe:
  · index.html               la portada del sitio (ES por defecto, botón ES/EN): el juego, capturas y TODOS los cuentos con
                             su portada, edad, «Incluido»/«¡Nuevo!», el principio de la página 1 (una o dos frases),
                             «Escuchar» (libros/<id>/es_p1.mp3 o en_p1.mp3), «Leer» (→ el lector) y el App Store.
                             El CSS (web/estilo.css) y el JS (web/app.js) van DENTRO: se editan allí y se vuelve a ejecutar.
  · web/portadas/<id>.jpg    miniaturas 480×640 (≈40 KB); solo se rehacen si la portada es más nueva (dibujos rehechos).
  · web/og.jpg               1200×630 para compartir (WhatsApp, X, Facebook…): mosaico de portadas + icono + «N cuentos».
  · web/icono.jpg, icono-180.png, favicon.png y web/capturas/*.jpg   solo si faltan (del repo del juego).
  · lector.html              [19-oct, él: «no se ven las imágenes del cuento: solo se puede escuchar, tampoco leer»] EL LECTOR:
                             lector.html?id=<id>[&lang=en][#n] (URL para compartir). Portada, una hoja por página con su dibujo,
                             su texto y «Escuchar» (es_pN.mp3 / en_pN.mp3), deslizar o flechas, ES/EN y una hoja final. Estático:
                             web/lector.css y web/lector.js van dentro; los datos, en web/cuentos/<id>.json.
  · web/cuentos/<id>.json    lo que el lector puede enseñar: título, edad, nº de páginas y SOLO las páginas legibles en la web
                             (texto es/en y su dibujo, como Libro.Dibujo del juego). Sin las preguntas del final.
  · web/paginas/<id>/pN.jpg  los dibujos de esas páginas, 600×800 (≈60 KB).
TODO GRATIS (5-dic-2026, ver TODO_GRATIS): todos los cuentos ENTEROS y todas las canciones ENTERAS, también los que vayan saliendo.
Lo de abajo (lista fija y muestras) queda solo como historia, por si algún día se quiere volver atrás (TODO_GRATIS = False).
ENTEROS O MUESTRA: [19-oct, él: «que se lean enteros en la web los que hay ahora, pero los que vayan saliendo a partir de
ahora, esos no»] web/enteros.json es una lista FIJA (los 40 del 19-oct-2026; este script NUNCA la amplía): los que están, enteros;
los demás, las MUESTRA primeras páginas y después «¿Quieres saber cómo sigue? Léelo entero en Sumanautas» (App Store).
«Incluido» = como el juego (TiendaCuentos.DePago): los de regalo y los de antes del 8-oct-2026. «¡Nuevo!» = la última tanda.
[30-oct] CANCIONES: la sección «Canciones para aprender inglés/español» y cancion.html (ver canciones()).
[20-nov] Con el botón de Google Play al lado del del App Store (antes: «nunca nombra Android ni Google Play»).
[14-dic] Y las PÁGINAS FIJAS para Google: cuento/ y story/ (cada cuento en español e inglés), cancion/ y song/ (cada canción),
sitemap.xml y 404.html (ver «PÁGINAS FIJAS PARA GOOGLE»). Se suben a git con index.html.
No toca privacidad.html ni soporte.html (los enlaza el App Store), ni hace git; nunca catalogo.json, libros/ ni canciones/.

Uso:  python3 web/genera_web.py        (cada lunes, después de genera_libro.py: ver «publica» en genera_libro.py)"""
import datetime, glob, hashlib, html, io, json, os, re, subprocess, sys, urllib.parse
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

WEB = os.path.dirname(os.path.abspath(__file__))
BIB = os.path.dirname(WEB)
JUEGO = os.path.expanduser("~/Desktop/Sumanautas/Sumanautas-Unity")
ICONO = os.path.join(JUEGO, "herramientas", "icono", "icono_1024.png")
CAPTURAS_DE = os.path.join(JUEGO, "herramientas", "tienda_appstore", "tienda_final", "es-ES", "mac")
FUENTE = "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf"

SITIO = "https://mizen87.github.io/sumanautas-libros/"
APP_ID = "6820056090"
APP_STORE = f"https://apps.apple.com/app/id{APP_ID}?pt=127004782&ct=web_libros&mt=8"
GOOGLE_PLAY = "https://play.google.com/store/apps/details?id=com.jucabime.sumanautas&referrer=utm_source%3Dweb%26utm_medium%3Dweb%26utm_campaign%3Dweb_libros"   # [20-nov] el botón de Google al lado del de Apple
JUCABIME = "https://jucabime.com"
# [1-ene-2027] «Sumanautas: La Película», gratis en YouTube: enlace en la portada y datos para Google (datos_google)
PELICULA_ID = "prwHHkRMynM"
PELICULA = f"https://www.youtube.com/watch?v={PELICULA_ID}"
PELICULA_FECHA = ""           # el día que se publicó en YouTube («2026-12-25»): Google lo exige para VideoObject; vacío = solo Movie
# [5-dic-2026, él: «quiero hacer que la web de Sumanautas, los cuentos y canciones sean gratis, querría quitar lo de que solo se
# pueden escuchar/leer un número determinado»] → todo entero en la web, también lo nuevo. Manda sobre la lista fija del 19-oct
# (web/enteros.json) y sobre las 20 canciones enteras del 30-oct (ENTERAS_CANCIONES).
TODO_GRATIS = True
MUESTRA = 3                   # páginas que se pueden leer en la web de los cuentos que NO están en web/enteros.json (sin TODO_GRATIS)
ENTEROS = os.path.join(WEB, "enteros.json")
CORTE = "2026-10-08"          # TiendaCuentos.Corte: desde ese día, los cuentos nuevos van a la tienda del castillo (puntos)

TRAMOS = {   # id: (es, en, edades es, edades en, emoji) — como en el juego (Textos.cs: tramo_*)
    "peques":       ("Peques", "Little ones", "4-6 años", "Ages 4-6", "🐣"),
    "exploradores": ("Exploradores", "Explorers", "7-10 años", "Ages 7-10", "🧭"),
    "aventureros":  ("Aventureros", "Adventurers", "11-15 años", "Ages 11-15", "🚀"),
    "maestros":     ("Maestros", "Masters", "16+ años", "Ages 16+", "🎓"),
}
ORDEN_TRAMO = list(TRAMOS)
CHIPS = [("🔢", "Mates", "Math"), ("📚", "Cuentos nuevos cada semana", "New stories every week"),
         ("🤖", "Robótica", "Robotics"), ("🎵", "Música", "Music"), ("💬", "Inglés", "English"),
         ("🧑‍🚀", "Carné de astronauta", "Astronaut card"), ("🌙", "La Luna y Marte", "The Moon and Mars")]
# (archivo de tienda_final/es-ES/mac, nombre en web/capturas, pie es, pie en): las de Mac SIN su título (se recorta el juego)
CAPTURAS = [("01_01_pueblo.png", "pueblo", "Explora Puerto Suma", "Explore Puerto Suma"),
            ("02_05_ejercicio.png", "escuela", "Aprende paso a paso en la escuela", "Learn step by step at school"),
            ("04_06_marte_colonia.png", "marte", "Construye tu colonia en Marte", "Build your colony on Mars"),
            ("05_08_galaxia.png", "galaxia", "Viaja por el sistema solar", "Travel across the solar system")]
RECORTE_CAPTURA = (170, 308, 2710, 1735)   # el juego dentro de la captura de 2880×1800 (compone_tienda.py: banda 17 %, 16:9)
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def e(s):
    return html.escape(str(s), quote=True)


def aviso(*a):
    print("  ⚠", *a, file=sys.stderr)


# ── lo mismo que el juego (TiendaCuentos.cs) ──
def es_fecha(s):
    return isinstance(s, str) and len(s) >= 10 and s[4] == "-" and s[7] == "-" and (s[:4] + s[5:7] + s[8:10]).isdigit()


def fecha_de(b):
    return b["fecha"][:10] if es_fecha(b.get("fecha")) else b["id"][:10] if es_fecha(b["id"]) else ""


def de_pago(b):
    f = fecha_de(b)
    return not b.get("gratis") and bool(f) and f >= CORTE


def orden(b):
    return fecha_de(b) or (b["publicado"][:10] if es_fecha(b.get("publicado")) else "")


def dibujo(lj, i):
    """Como Libro.Dibujo(i) del juego (Libros.cs): la página i (desde 0) enseña el último de «dibujos» que no pasa de ella
    (los dibujos se estrenan en esas páginas y las demás repiten el último); sin «dibujos», uno por página."""
    p, dib = i + 1, lj.get("dibujos") or []
    if not dib: return p
    mejor = dib[0]
    for d in dib:
        if mejor < d <= p: mejor = d
    return mejor


def enteros():
    """Los ids que la web deja leer enteros (lista FIJA del 19-oct-2026: aquí solo se lee, nunca se amplía)."""
    try: return set(json.load(open(ENTEROS, encoding="utf-8"))["ids"])
    except Exception as ex: aviso("sin web/enteros.json (todos irán con muestra):", ex); return set()


def datos_lector(b, lj, entero):
    """web/cuentos/<id>.json: SOLO lo que se puede leer en la web (enteros: todo; los demás, MUESTRA páginas). Sin preguntas."""
    pags = lj.get("paginas") or []
    arch = set(b.get("archivos", []))
    legibles = []
    for i, p in enumerate(pags if entero else pags[:MUESTRA]):
        d = dibujo(lj, i)
        legibles.append({"es": p.get("es", ""), "en": p.get("en", "") or p.get("es", ""),
                         "d": d if f"p{d}.jpg" in arch or os.path.exists(os.path.join(BIB, "libros", b["id"], f"p{d}.jpg")) else 0,
                         "audio": f"es_p{i + 1}.mp3" in arch and f"en_p{i + 1}.mp3" in arch})
    tit = b["titulo"]
    return {"id": b["id"], "titulo": [tit[0], tit[1] if len(tit) > 1 else tit[0]], "tramo": b["tramo"], "entero": entero,
            "total": len(pags), "titulo_audio": "es_titulo.mp3" in arch and "en_titulo.mp3" in arch, "paginas": legibles,
            "seo": seo_cuento(b)}


def escribe_si_cambia(ruta, texto):
    try:
        if open(ruta, encoding="utf-8").read() == texto: return False
    except FileNotFoundError: pass
    tmp = ruta + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f: f.write(texto)
    os.replace(tmp, ruta)
    return True


# ── el principio de la página 1: la primera frase o dos (hasta ~90 letras; nunca el cuento) ──
FIN = re.compile(r'[.!?…]+[»”"’)]*\s+')
EMPIEZA = re.compile(r'—?\s?[¡¿«“"\'A-ZÁÉÍÓÚÑÜ0-9]')


def frases(t):
    t = re.sub(r"\s+", " ", t).strip()
    out, ini = [], 0
    for m in FIN.finditer(t):
        if EMPIEZA.match(t, m.end()):          # «—dijo», «cry the ducklings»: la frase sigue
            out.append(t[ini:m.end()].strip()); ini = m.end()
    if ini < len(t): out.append(t[ini:].strip())
    return [f for f in out if f]


def trozo(t, minimo=90, maximo=230):
    r, n = "", 0
    for f in frases(t):
        if r and (len(r) >= minimo or (n >= 2 and len(r) >= 50) or n >= 4 or len(r) + 1 + len(f) > maximo): break
        r = (r + " " + f).strip(); n += 1
    if len(r) > maximo:                          # una frase larguísima: se corta en una coma (o, si no, por palabras)
        corte = max(r.rfind(s, 0, maximo) for s in (", ", ": ", "; "))
        r = r[:corte] if corte > 100 else r[:maximo].rsplit(" ", 1)[0].rstrip(",;:—-")
    if r.endswith("…") or (r.endswith(".") and not r.endswith("..")): r = r[:-1]   # la web pone «…» detrás (CSS)
    return r


def fecha_bonita(f):
    d = datetime.date.fromisoformat(f[:10])
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}", f"{MONTHS[d.month - 1]} {d.day}, {d.year}"


# ── imágenes ──
def guarda_jpg(im, dst, objetivo, calidades=(84, 80, 76, 72, 68, 64, 60, 56, 52)):
    for q in calidades:
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=q, optimize=True, progressive=True)
        if buf.tell() <= objetivo: break
    tmp = dst + ".tmp"
    with open(tmp, "wb") as f: f.write(buf.getvalue())
    os.replace(tmp, dst)


def miniatura(src, dst):
    if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src): return False
    im = ImageOps.fit(Image.open(src).convert("RGB"), (480, 640), Image.LANCZOS)
    guarda_jpg(im, dst, 40_000)
    return True


def dibujo_web(src, dst):
    if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src): return False
    im = ImageOps.fit(Image.open(src).convert("RGB"), (600, 800), Image.LANCZOS)
    guarda_jpg(im, dst, 65_000, calidades=(76, 72, 68, 64, 60, 56))
    return True


def redondea(im, radio):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, im.width - 1, im.height - 1], radio, fill=255)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(im.convert("RGB"), (0, 0), m)
    return out


def version(n):
    """Las 8 primeras letras del md5 de web/<n> (para «?v=…»: si el archivo cambia, la dirección también)."""
    f = os.path.join(WEB, n)
    return hashlib.md5(open(f, "rb").read()).hexdigest()[:8] if os.path.exists(f) else "0"


def iconos():
    hechos = []
    faltan = [n for n in ("icono.jpg", "icono-180.png", "favicon.png") if not os.path.exists(os.path.join(WEB, n))]
    if not faltan: return hechos
    if not os.path.exists(ICONO): aviso("no encuentro el icono del juego:", ICONO); return hechos
    im = Image.open(ICONO).convert("RGB")
    for n in faltan:
        d = os.path.join(WEB, n)
        if n == "icono.jpg": guarda_jpg(im.resize((256, 256), Image.LANCZOS), d, 28_000)
        else: im.resize((180, 180) if "180" in n else (64, 64), Image.LANCZOS).save(d, "PNG", optimize=True)
        hechos.append(n)
    return hechos


def capturas():
    os.makedirs(os.path.join(WEB, "capturas"), exist_ok=True)
    hechos = []
    for src, nombre, _, _ in CAPTURAS:
        d = os.path.join(WEB, "capturas", nombre + ".jpg")
        if os.path.exists(d): continue
        s = os.path.join(CAPTURAS_DE, src)
        if not os.path.exists(s): aviso("falta la captura", s); continue
        im = Image.open(s).convert("RGB")
        if im.size != (2880, 1800): aviso("la captura no es de 2880×1800, se usa entera:", s); rec = im
        else: rec = im.crop(RECORTE_CAPTURA)
        guarda_jpg(ImageOps.fit(rec, (800, 450), Image.LANCZOS), d, 75_000)
        hechos.append(nombre)
    return hechos


def degradado(w, h, a, b):
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / (h - 1)
        d.line([(0, y), (w, y)], fill=tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)))
    return im


def fuente(tam):
    try: return ImageFont.truetype(FUENTE, tam)
    except Exception: return ImageFont.load_default(size=tam)


def og(libros, total):
    """1200×630: a la derecha, un mosaico inclinado de portadas; a la izquierda, el icono, el nombre y «N cuentos»."""
    W, H = 1200, 630
    base = degradado(W, H, (63, 169, 245), (24, 92, 196)).convert("RGBA")
    cw, ch, hueco, cols, filas = 170, 227, 18, 5, 4
    capa = Image.new("RGBA", (cols * (cw + hueco) + hueco, filas * (ch + hueco) + ch), (0, 0, 0, 0))
    sombra = Image.new("RGBA", capa.size, (0, 0, 0, 0))
    ds = ImageDraw.Draw(sombra)
    tapas = [Image.open(os.path.join(WEB, "portadas", b["id"] + ".jpg")) for b in libros]
    k = 0
    for c in range(cols):
        baja = (c % 2) * (ch // 2) - ch // 3
        for f in range(filas):
            x, y = hueco + c * (cw + hueco), hueco + f * (ch + hueco) + baja
            t = ImageOps.fit(tapas[k % len(tapas)].convert("RGB"), (cw - 8, ch - 8), Image.LANCZOS); k += 1
            marco = Image.new("RGB", (cw, ch), (255, 255, 255)); marco.paste(t, (4, 4))
            ds.rounded_rectangle([x + 4, y + 10, x + cw + 4, y + ch + 10], 16, fill=(8, 30, 80, 110))
            capa.alpha_composite(redondea(marco, 16), (x, y))
    sombra = sombra.filter(ImageFilter.GaussianBlur(8))
    sombra.alpha_composite(capa)
    capa = sombra.rotate(9, expand=True, resample=Image.BICUBIC)
    base.alpha_composite(capa, (430, (H - capa.height) // 2))
    velo = Image.new("L", (W, H), 0)
    dv = ImageDraw.Draw(velo)
    for x in range(W):
        a = 236 if x < 470 else max(0, int(236 * (1 - (x - 470) / 190)))
        dv.line([(x, 0), (x, H)], fill=a)
    base.paste(Image.new("RGBA", (W, H), (28, 104, 206, 255)), (0, 0), velo)
    d = ImageDraw.Draw(base)
    if os.path.exists(os.path.join(WEB, "icono.jpg")):
        ic = Image.open(os.path.join(WEB, "icono.jpg")).convert("RGB").resize((132, 132), Image.LANCZOS)
        d.rounded_rectangle([60, 56, 60 + 140, 56 + 140], 34, fill=(255, 255, 255))
        base.alpha_composite(redondea(ic, 30), (64, 60))
    def texto(xy, s, tam, color, sombra=True):
        f = fuente(tam)
        if sombra: d.text((xy[0] + 3, xy[1] + 4), s, font=f, fill=(10, 40, 100))
        d.text(xy, s, font=f, fill=color)
    texto((60, 222), "Sumanautas", 78, (255, 255, 255))
    texto((62, 322), f"{total} cuentos con valores", 38, (255, 255, 255))
    texto((62, 368), "y mucho humor", 38, (255, 255, 255))
    texto((62, 428), "¡Nuevos cada semana!", 38, (255, 214, 64))
    lema = "Juego educativo 3D, sin anuncios"     # (Arial Rounded no tiene «·»)
    ancho = d.textlength(lema, font=fuente(25))
    d.rounded_rectangle([60, 506, 60 + ancho + 48, 562], 28, fill=(255, 255, 255))
    texto((84, 519), lema, 25, (24, 92, 196), sombra=False)
    guarda_jpg(base.convert("RGB"), os.path.join(WEB, "og.jpg"), 190_000, calidades=(84, 80, 76, 72))


# ── la página ──
def badge_app(clase=""):
    manzana = ('<svg viewBox="0 0 384 512" aria-hidden="true" focusable="false"><path fill="currentColor" d="M318.7 268.7c-.2-36.7 '
               '16.4-64.4 50-84.8-18.8-26.9-47.2-41.7-84.7-44.6-35.5-2.8-74.3 20.7-88.5 20.7-15 0-49.4-19.7-76.4-19.7C63.3 141.2 4 '
               '184.8 4 273.5q0 39.3 14.4 81.2c12.8 36.7 59 126.7 107.2 125.2 25.2-.6 43-17.9 75.8-17.9 31.8 0 48.3 17.9 76.4 17.9 '
               '48.6-.7 90.4-82.5 102.6-119.3-65.2-30.7-61.7-90-61.7-91.9zm-56.6-164.2c27.3-32.4 24.8-61.9 24-72.5-24.1 1.4-52 16.4-67.9 '
               '34.9-17.5 19.8-27.8 44.3-25.6 71.9 26.1 2 49.9-11.4 69.5-34.3z"/></svg>')   # glifo de Font Awesome Free (CC BY 4.0)
    return (f'<a class="appstore {clase}" href="{APP_STORE}" rel="noopener" aria-label="Descárgalo en el App Store" '
            f'data-en-aria="Download on the App Store">{manzana}<span><small data-en="Download on the">Descárgalo en el</small>'
            f'<b>App Store</b></span></a>')

def badge_play(clase=""):
    # [20-nov, él: «en la web de cuentos y canciones no está el botón de descárgala en Google, solo el de Apple, ponme el enlace en botón
    # para Google al lado del de App Store»] El mismo estilo que el del App Store (negro, texto blanco), con el triángulo de Google Play.
    triangulo = ('<svg viewBox="0 0 512 512" aria-hidden="true" focusable="false"><path fill="currentColor" d="M325.3 234.3L104.6 13l280.8 '
                 '161.2-60.1 60.1zM47 0C34 6.8 25.3 19.2 25.3 35.3v441.3c0 16.1 8.7 28.5 21.7 35.3l256.6-256L47 0zm425.2 225.6l-58.9-34.1-65.7 '
                 '64.5 65.7 64.5 60.1-34.1c18-14.3 18-46.5-1.2-60.8zM104.6 499l280.8-161.2-60.1-60.1L104.6 499z"/></svg>')   # glifo de Font Awesome Free (CC BY 4.0)
    return (f'<a class="googleplay {clase}" href="{GOOGLE_PLAY}" rel="noopener" aria-label="Disponible en Google Play" '
            f'data-en-aria="Get it on Google Play">{triangulo}<span><small data-en="Get it on">Disponible en</small>'
            f'<b>Google Play</b></span></a>')


def tiendas(clase=""):
    """[20-nov] Los dos botones juntos: App Store y, a su lado, Google Play."""
    return f'<span class="tiendas">{badge_app(clase)}{badge_play(clase)}</span>'


def tiendas_en(idi):
    """[15-dic] Los botones de las tiendas ya en inglés (en las páginas sin app.js no hay quien los traduzca)."""
    h = tiendas()
    if idi != "en": return h
    h = re.sub(r'aria-label="[^"]*"(\s+)data-en-aria="([^"]*)"', r'aria-label="\2"', h)
    return re.sub(r'(<small) data-en="([^"]*)">[^<]*<', r'\1>\2<', h)


def tarjeta(b, n, ultima):
    t = TRAMOS[b["tramo"]]
    idq = urllib.parse.quote(b["id"])
    url = fija_cuento(b["id"], "es")          # [14-dic] su página fija (web/app.js la cambia a story/… con la web en inglés)
    entero = b["_entero"]
    leer_es, leer_en = ("Leer", "Read") if entero else ("Leer el principio", "Read the beginning")
    tienda_es, tienda_en = (("Más cuentos en Sumanautas", "More stories in Sumanautas") if entero
                            else ("Léelo entero en Sumanautas", "Read it all in Sumanautas"))
    sellos = []
    if orden(b) == ultima: sellos.append('<span class="sello nuevo" data-en="New!">¡Nuevo!</span>')
    if not de_pago(b):
        # ([19-oct] «Incluido», no «Gratis»: en el juego la Librería va con el desbloqueo del juego completo; así no confunde)
        sellos.append('<span class="sello gratis" title="Incluido en la Librería de Puerto Suma" '
                      'data-en-title="Included in the Puerto Suma Bookshop" data-en="Included">Incluido</span>')
    ruta = "libros/" + urllib.parse.quote(b["id"]) + "/"
    tes, ten = b["titulo"][0], b["titulo"][1] if len(b["titulo"]) > 1 else b["titulo"][0]
    oir = ""
    if "es_p1.mp3" in b.get("archivos", []) and "en_p1.mp3" in b.get("archivos", []):
        oir = (f'<button type="button" class="oir" aria-pressed="false" aria-describedby="t{n}" data-audio-es="{ruta}es_p1.mp3" '
               f'data-audio-en="{ruta}en_p1.mp3"><span class="ico" aria-hidden="true"></span>'
               f'<span class="txt">Escuchar</span></button>')
    return f"""
    <li class="cuento t-{b['tramo']}" data-tramo="{b['tramo']}" id="{e(b['id'])}">
      <a class="tapa" href="{url}" data-lector="{e(b['id'])}">
        <img src="web/portadas/{idq}.jpg" width="480" height="640" loading="lazy" decoding="async" alt="Leer «{e(tes)}»" data-en-alt="Read “{e(ten)}”">
        {'<span class="sellos-tapa">' + ''.join(sellos) + '</span>' if sellos else ''}
      </a>
      <div class="info">
        <p class="edad" data-en="{e(t[1])} · {e(t[3])}">{e(t[0])} · {e(t[2])}</p>
        <h3 id="t{n}"><a href="{url}" data-lector="{e(b['id'])}" data-en="{e(ten)}">{e(tes)}</a></h3>
        <p class="trozo" data-en="{e(b['_trozo_en'])}">{e(b['_trozo_es'])}</p>
      </div>
      <div class="botones">
        <div class="fila">
          {oir}
          <a class="leer-l" href="{url}" data-lector="{e(b['id'])}" aria-describedby="t{n}"><span class="libro" aria-hidden="true"></span><span data-en="{leer_en}">{leer_es}</span></a>
        </div>
        <a class="leer" href="{APP_STORE}" rel="noopener" aria-describedby="t{n}"><span data-en="{tienda_en}">{tienda_es}</span> <span aria-hidden="true">→</span></a>
      </div>
    </li>"""


# ═══════════════════ [30-oct, él] LAS CANCIONES ═══════════════════
# «móntalo en la web también, el apartado de las canciones; según el idioma que tengamos establecido en la web saldrán en el
# idioma contrario» (web en español → cantadas en inglés; web en inglés → en español) y «solo 20 de cada… luego bloquea al
# cantar un 10 % o así de canción». Los mp3, portadas y el catálogo los pone herramientas/canciones/publica_web.py (repo del
# juego) en canciones/; aquí: web/canciones/<id>.jpg (miniatura), web/canciones.json (lo que necesita cancion.html) y la sección.
CANCIONES = os.path.join(BIB, "canciones")
ENTERAS_CANCIONES = 20
MUESTRA_CANCION = 0.10


def canciones():
    """Las canciones de la web (las más nuevas primero) y web/canciones.json; [] si aún no hay."""
    try: cat = json.load(open(os.path.join(CANCIONES, "canciones.json"), encoding="utf-8"))
    except Exception: return []
    os.makedirs(os.path.join(WEB, "canciones"), exist_ok=True)
    datos, lista = [], []
    n = -1
    for c in cat.get("canciones", []):
        # [2-nov, él: «3 canciones exclusivas para escuelas de infantil… una sección al principio»] las de infantil (1-3 años): siempre
        # enteras y en su sección, arriba; no cuentan para las 20
        inf = bool(c.get("infantil"))
        if not inf: n += 1
        d = os.path.join(CANCIONES, c["id"])
        entera = TODO_GRATIS or inf or n < ENTERAS_CANCIONES      # [5-dic] TODO_GRATIS: todas enteras
        if not all(os.path.exists(os.path.join(d, f)) for f in (["en.mp3", "es.mp3"] if entera else ["en_muestra.mp3", "es_muestra.mp3"]) + ["portada.jpg"]):
            aviso("canción sin sus archivos, no sale:", c["id"]); continue
        mini = os.path.join(WEB, "canciones", c["id"] + ".jpg")
        if not os.path.exists(mini) or os.path.getmtime(mini) < os.path.getmtime(os.path.join(d, "portada.jpg")):
            im = Image.open(os.path.join(d, "portada.jpg")).convert("RGB"); im.thumbnail((480, 480)); guarda_jpg(im, mini, 70)
        x = {"id": c["id"], "t": [c["titulo_es"], c["titulo_en"]], "entera": entera}
        if inf: x["inf"] = True
        x["seo"] = seo_cancion(c, inf)                  # [14-dic] el título y la descripción de su página fija
        for idi in ("en", "es"):
            l = c[idi]; corte = l["duracion"] * (1 if entera else MUESTRA_CANCION)
            x[idi] = {"d": round(corte, 2), "l": [[ln["texto"], ln["ini"], [w["ini"] for w in ln["palabras"]], ln.get("trad", "")] for ln in l["lineas"] if entera or ln["ini"] < corte - 1]}
        datos.append(x); lista.append(dict(c, _n=n, _entera=entera, _inf=inf, _x=x))
    escribe_si_cambia(os.path.join(WEB, "canciones.json"), json.dumps({"canciones": datos}, ensure_ascii=False, separators=(",", ":")) + "\n")
    return [c for c in lista if c["_inf"]] + list(reversed([c for c in lista if not c["_inf"]]))


def tarjeta_cancion(c):
    """Una canción: con la web en español, su título en INGLÉS (es la que se canta) y debajo en español; en inglés, al revés."""
    idq = urllib.parse.quote(c["id"])
    candado = ('<span class="sello muestra" data-en="Ages 1-3">1-3 años</span>' if c.get("_inf") else
               "" if c["_entera"] else '<span class="sello muestra" data-en="Preview">Muestra</span>')
    return f"""
    <li class="cancion" id="c-{e(c['id'])}">
      <a class="tapa-c" href="{fija_cancion(c['id'], 'es')}" data-cancion="{e(c['id'])}">
        <img src="web/canciones/{idq}.jpg" width="480" height="480" loading="lazy" decoding="async" alt="" >
        <img class="bandera-c" src="web/bandera_gb.png" data-en-src="web/bandera_es.png" width="34" height="24" alt="Cantada en inglés" data-en-alt="Sung in Spanish">
        {candado}
      </a>
      <h3><a href="{fija_cancion(c['id'], 'es')}" data-cancion="{e(c['id'])}" data-en="{e(c['titulo_es'])}">{e(c['titulo_en'])}</a></h3>
      <p class="sub" data-en="{e(c['titulo_en'])}">{e(c['titulo_es'])}</p>
    </li>"""


def seccion_canciones(lista):
    if not lista: return ""
    inf = [c for c in lista if c.get("_inf")]
    tarjetas = "".join(tarjeta_cancion(c) for c in lista if not c.get("_inf"))
    infantil = "" if not inf else f"""
  <h3 class="titulo-sub" data-en="Little ones · ages 1 to 3">Infantil · de 1 a 3 años</h3>
  <p class="entradilla" data-en="To start the day at nursery school: saying hello, waking up the body and feelings, with gestures and a calm ending to sit in the circle.">Para empezar el día en la escuela infantil: saludar, despertar el cuerpo y las emociones, con gestos y un final tranquilo para sentarse en el corro.</p>
  <ul class="lista-canciones">{"".join(tarjeta_cancion(c) for c in inf)}
  </ul>
  <h3 class="titulo-sub" data-en="For all ages">Para todas las edades</h3>"""
    return f"""
<section id="canciones" class="canciones envoltorio" aria-labelledby="h-can">
  <h2 class="titulo-seccion" id="h-can" data-en="Songs to learn Spanish">Canciones para aprender inglés</h2>
  <p class="entradilla" data-en="Original songs sung in Spanish, with the lyrics lighting up word by word as they're sung and the translation at the touch of a button. Grammar for real (the past, comparing, the future…) with a catchy chorus for the little ones.">Canciones originales cantadas en inglés, con la letra iluminándose palabra a palabra al cantar y la traducción con un botón. Gramática de verdad (el pasado, comparar, el futuro…) con un estribillo pegadizo para los peques.</p>
{chips_canciones()}
{infantil}
  <ul class="lista-canciones">{tarjetas}
  </ul>
</section>
"""


# [30-oct, él: «en esa web no puedo ver el tráfico… pon el que tú creas, sin cookies» → GoatCounter] El contador de visitas: invisible
# (no se enseña ningún número: él, «eso puede espantar»), sin cookies ni datos personales. Su código, en web/goatcounter.txt (si no
# está, no se pone nada). Las estadísticas las ve él en https://<código>.goatcounter.com.
def contador():
    try: codigo = open(os.path.join(WEB, "goatcounter.txt"), encoding="utf-8").read().strip()
    except Exception: return ""
    if not re.fullmatch(r"[a-z0-9-]{2,50}", codigo or ""): return ""
    return f'<script data-goatcounter="https://{codigo}.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>'


def chips_temas():
    """[15-dic] En la portada, los temas de los cuentos (a sus páginas); web/app.js cambia el enlace con la web en inglés."""
    if not temas().get("temas"): return ""
    ks = ["dormir", "valentia", "honestidad", "emociones", "amistad", "generosidad", "perseverancia"]
    a = "".join(f'<a href="{url_tema(k, "es")}" data-en-href="{url_tema(k, "en")}" data-en="{e(nombre_tema(k, "en"))}">{e(nombre_tema(k, "es"))}</a>' for k in ks)
    return (f'<nav class="temas" aria-label="Cuentos por tema" data-en-aria="Stories by topic">{a}'
            f'<a class="todos" href="{url_tema("", "es")}" data-en-href="{url_tema("", "en")}" data-en="All topics and ages →">Todos los temas y edades →</a></nav>')


def chips_canciones():
    if not temas().get("temas"): return ""
    return (f'<nav class="temas" aria-label="Canciones por gramática" data-en-aria="Songs by grammar topic">'
            f'<a class="todos" href="{url_canciones("es")}" data-en-href="{url_canciones("en")}" data-en="By grammar topic: preterite, ser vs. estar… →">Por gramática: past simple, comparativos… →</a></nav>')


def datos_google():
    """[1-ene-2027] Los datos estructurados de la portada (schema.org, JSON-LD): la web, el juego y la película. Solo datos ciertos:
    sin precio ni valoraciones (no están en este repo). No se ejecuta nada ni se pide nada a YouTube al abrir la web."""
    web, juego, peli, org = SITIO + "#web", SITIO + "#juego", SITIO + "#pelicula", JUCABIME + "/#organizacion"
    play = GOOGLE_PLAY.split("&")[0]           # sin el «referrer» de las campañas
    mini = f"https://i.ytimg.com/vi/{PELICULA_ID}/hqdefault.jpg"
    pelicula = {"@type": "Movie", "@id": peli, "name": "Sumanautas: La Película", "url": PELICULA, "image": mini,
                "description": "La película de Sumanautas, gratis en YouTube.", "isAccessibleForFree": True,
                "about": {"@id": juego}, "potentialAction": {"@type": "WatchAction", "target": PELICULA}}
    if PELICULA_FECHA:
        pelicula["video"] = {"@type": "VideoObject", "name": pelicula["name"], "description": pelicula["description"],
                             "thumbnailUrl": mini, "uploadDate": PELICULA_FECHA, "url": PELICULA,
                             "embedUrl": f"https://www.youtube.com/embed/{PELICULA_ID}"}
    datos = {"@context": "https://schema.org", "@graph": [
        {"@type": "Organization", "@id": org, "name": "jucabime", "url": JUCABIME},
        {"@type": "WebSite", "@id": web, "name": "Sumanautas", "url": SITIO,
         "description": "Cuentos y canciones de Sumanautas, gratis, en español y en inglés.",
         "inLanguage": ["es", "en"], "publisher": {"@id": org}, "about": {"@id": juego}},
        {"@type": "SoftwareApplication", "@id": juego, "name": "Sumanautas", "url": SITIO,
         "description": "Aventura educativa en 3D para aprender mates, robótica, música e inglés, con cuentos narrados. Sin anuncios.",
         "applicationCategory": "EducationalApplication", "operatingSystem": "iOS, iPadOS, macOS, Android",
         "image": SITIO + "web/icono.jpg", "screenshot": [f"{SITIO}web/capturas/{n}.jpg" for _, n, _, _ in CAPTURAS],
         "downloadUrl": [APP_STORE, play], "sameAs": [APP_STORE, play], "author": {"@id": org}},
        pelicula]}
    return ('<script type="application/ld+json">\n' + json.dumps(datos, ensure_ascii=False, indent=1).replace("</", "<\\/")
            + "\n</script>")


def pagina(libros, actualizado, lista_canciones=()):
    total = len(libros)
    ultima = max(orden(b) for b in libros)
    cuenta = {k: sum(1 for b in libros if b["tramo"] == k) for k in TRAMOS}
    gratis = sum(1 for b in libros if not de_pago(b))
    f_es, f_en = fecha_bonita(actualizado or ultima)
    css = open(os.path.join(WEB, "estilo.css"), encoding="utf-8").read()
    js = open(os.path.join(WEB, "app.js"), encoding="utf-8").read()
    v_og = hashlib.md5(open(os.path.join(WEB, "og.jpg"), "rb").read()).hexdigest()[:8]
    v_ic = version("icono.jpg"); v_180 = version("icono-180.png"); v_fav = version("favicon.png")      # ([21-oct, él: «aún no me sale el nuevo icono»] con su versión: al cambiar, el navegador lo vuelve a bajar)
    abanico, vistos = [], set()             # 3 portadas de la última tanda, de edades distintas (la del medio, delante)
    for b in libros:
        if b["tramo"] not in vistos and len(abanico) < 3: abanico.append(b); vistos.add(b["tramo"])
    abanico = [abanico[1], abanico[0], abanico[2]] if len(abanico) == 3 else abanico
    titulo_es = "Sumanautas · Cuentos para niños y una aventura educativa en 3D"
    titulo_en = "Sumanautas · Stories for kids and a 3D learning adventure"
    desc_es = (f"{total} cuentos con valores y humor, narrados en español e inglés, y una aventura en 3D donde aprendes mates, "
               "robótica, música e inglés sin darte cuenta. Sin anuncios.")
    desc_en = (f"{total} stories full of values and humour, narrated in Spanish and English, and a 3D adventure where you learn "
               "math, robotics, music and English without noticing. No ads.")
    og_titulo = f"Sumanautas · {total} cuentos y una aventura en 3D para aprender"
    filtros = [f'<button type="button" data-tramo="todos" aria-pressed="true"><b data-en="All">Todos</b>'
               f'<small data-en="{total} stories">{total} cuentos</small></button>']
    for k, t in TRAMOS.items():
        filtros.append(f'<button type="button" class="t-{k}" data-tramo="{k}" aria-pressed="false"><b><span aria-hidden="true">{t[4]} </span>'
                       f'<span data-en="{e(t[1])}">{e(t[0])}</span></b><small data-en="{e(t[3])} · {cuenta[k]}">{e(t[2])} · {cuenta[k]}</small></button>')
    chips = "".join(f'<li><span aria-hidden="true">{i}</span><span data-en="{e(en)}">{e(es)}</span></li>' for i, es, en in CHIPS)
    fotos = "".join(
        f'<li><img src="web/capturas/{n}.jpg" width="800" height="450" loading="lazy" decoding="async" alt="Captura del juego: {e(es)}" '
        f'data-en-alt="Game screenshot: {e(en)}"><p data-en="{e(en)}">{e(es)}</p></li>'
        for _, n, es, en in CAPTURAS if os.path.exists(os.path.join(WEB, "capturas", n + ".jpg")))
    tapas_abanico = "".join(f'<img src="web/portadas/{urllib.parse.quote(b["id"])}.jpg" width="480" height="640" alt="" decoding="async">' for b in abanico)
    tarjetas = "".join(tarjeta(b, n, ultima) for n, b in enumerate(libros, 1))
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title data-en="{e(titulo_en)}">{e(titulo_es)}</title>
<meta name="description" content="{e(desc_es)}" data-en-content="{e(desc_en)}">
<link rel="canonical" href="{SITIO}">{search_console()}
<meta name="theme-color" content="#3fa9f5">
<meta name="apple-itunes-app" content="app-id={APP_ID}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Sumanautas">
<meta property="og:url" content="{SITIO}">
<meta property="og:title" content="{e(og_titulo)}">
<meta property="og:description" content="{e(desc_es)}">
<meta property="og:image" content="{SITIO}web/og.jpg?v={v_og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Portadas de los cuentos de Sumanautas">
<meta property="og:locale" content="es_ES">
<meta property="og:locale:alternate" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(og_titulo)}">
<meta name="twitter:description" content="{e(desc_es)}">
<meta name="twitter:image" content="{SITIO}web/og.jpg?v={v_og}">
{datos_google()}
<link rel="icon" type="image/png" sizes="64x64" href="web/favicon.png?v={v_fav}">
<link rel="apple-touch-icon" href="web/icono-180.png?v={v_180}">
<style>
{css}
</style>
</head>
<body>
<a class="salta" href="#biblioteca" data-en="Skip to the stories">Saltar a los cuentos</a>
<header class="cielo">
  <div class="envoltorio">
    <nav class="barra" aria-label="Sumanautas">
      <a class="marca" href="./"><img src="web/icono.jpg?v={v_ic}" width="38" height="38" alt="">Sumanautas</a>
      <a class="web" href="{JUCABIME}">jucabime.com</a>
      <div class="idioma" role="group" aria-label="Idioma" data-en-aria="Language">
        <button type="button" data-idioma="es" aria-pressed="true" lang="es" title="Español"><img class="bandera" src="web/bandera_es.png" alt="" width="20" height="14">ES</button>
        <button type="button" data-idioma="en" aria-pressed="false" lang="en" title="English"><img class="bandera" src="web/bandera_gb.png" alt="" width="20" height="14">EN</button>
      </div>
    </nav>
    <div class="heroe">
      <div>
        <img class="icono-grande" src="web/icono.jpg?v={v_ic}" width="96" height="96" alt="Icono de Sumanautas" data-en-alt="Sumanautas app icon">
        <h1>Sumanautas</h1>
        <p class="gancho" data-en="The 3D adventure where you learn without even noticing">La aventura en 3D donde aprendes sin darte cuenta</p>
        <ul class="chips" aria-label="Lo que hay en el juego" data-en-aria="What's in the game">{chips}</ul>
        <ul class="lemas"><li data-en="No ads">Sin anuncios</li><li data-en="From age 4 to grandparents">De 4 años a los abuelos</li></ul>
        <div class="acciones">
          {tiendas()}
          <a class="boton-claro" href="#biblioteca" data-en="See the {total} stories ↓">Ver los {total} cuentos ↓</a>
          {'<a class="boton-claro" href="#canciones" data-en="Songs ↓">Canciones ↓</a>' if lista_canciones else ''}
        </div>
        <p class="autor"><span aria-hidden="true">🚀</span> <a href="https://jucabime.com/?page_id=190#sn-demo-box" data-en-href="https://jucabime.com/?page_id=222#sn-demo-box" rel="noopener" data-en="Try a 15-second interactive Sumanautas challenge in your browser">Prueba aquí un reto interactivo de Sumanautas en 15 segundos</a></p>
        <p class="autor"><span aria-hidden="true">🎬</span> <a href="{PELICULA}" rel="noopener" data-en="Watch the Sumanautas movie free on YouTube">Ver gratis «Sumanautas: La Película» en YouTube</a></p>
        <p class="autor"><span aria-hidden="true">🏫</span> <a href="https://jucabime.com/?page_id=214" data-en-href="https://jucabime.com/?page_id=225" rel="noopener" data-en="Schools, teachers &amp; PTAs: request free classroom access">¿Eres colegio, docente o AMPA? Solicita acceso gratuito para el aula</a></p>
        <p class="autor"><span aria-hidden="true">📖</span> <a href="https://jucabime.com/?p=302" data-en-href="https://jucabime.com/?p=303" rel="noopener" data-en="Read our guide for families and schools (no subscription)">Lee nuestra guía para familias y colegios (sin suscripción)</a></p>
        <p class="autor"><span data-en="A game by">Un juego de</span> <a href="{JUCABIME}">jucabime.com</a></p>
      </div>
      <div class="abanico" aria-hidden="true">{tapas_abanico}</div>
    </div>
  </div>
  <svg class="ola" viewBox="0 0 1440 56" preserveAspectRatio="none" aria-hidden="true" focusable="false"><path fill="#fff8ec" d="M0 30C240 66 480 2 720 22s480 30 720 2V56H0Z"/></svg>
</header>

<section class="juego envoltorio" aria-labelledby="h-juego">
  <h2 class="titulo-seccion" id="h-juego" data-en="Take a look inside">Así es el juego</h2>
  <ul class="carrusel">{fotos}</ul>
</section>

{seccion_canciones(lista_canciones)}
<main id="biblioteca" class="biblioteca envoltorio" aria-labelledby="h-bib">
  <h2 class="titulo-seccion" id="h-bib" data-en="The story library">La biblioteca de cuentos</h2>
  <p class="entradilla" data-en="{total} original stories full of values and humour, illustrated and read aloud in Spanish and English. Open one to read it with its pictures and listen to it, page by page.">{total} cuentos originales con valores y humor, ilustrados y narrados en voz alta en español y en inglés. Abre uno para leerlo con sus dibujos y escucharlo página a página.</p>
  <div class="semanal"><span data-en="📬 New stories arrive every week · Updated {f_en}">📬 Cada semana llegan cuentos nuevos · Actualizado el {f_es}</span></div>
  {chips_temas()}
  <div class="filtros" role="group" aria-label="Filtrar por edad" data-en-aria="Filter by age">
    {''.join(filtros)}
  </div>
  <p class="contador" aria-live="polite">Mostrando {total} cuentos</p>
  <ul class="cuentos">{tarjetas}
  </ul>

  <section class="ganas" aria-labelledby="h-ganas">
    <h2 id="h-ganas" data-en="And in the game, even more!">¡Y en el juego, mucho más!</h2>
    <p data-en="In Sumanautas every story is narrated aloud with the words lighting up as you go and questions at the end, inside a 3D adventure full of things to learn. And new stories arrive every week!">En Sumanautas cada cuento se lee narrado en voz alta, con las palabras iluminándose al leer y preguntas al final, dentro de una aventura en 3D llena de cosas que aprender. ¡Y cada semana llegan cuentos nuevos!</p>
    {tiendas()}
  </section>
</main>

<footer class="pie">
  <div class="envoltorio">
    <nav aria-label="Enlaces" data-en-aria="Links">
      <a href="{JUCABIME}">jucabime.com</a>
      <a href="{APP_STORE}" rel="noopener" data-en="Sumanautas on the App Store">Sumanautas en el App Store</a>
      <a href="{GOOGLE_PLAY}" rel="noopener" data-en="Sumanautas on Google Play">Sumanautas en Google Play</a>
      <a href="{PELICULA}" rel="noopener" data-en="The movie (YouTube)">La película (YouTube)</a>
      <a href="privacidad.html" data-en="Privacy">Privacidad</a>
      <a href="soporte.html" data-en="Support">Soporte</a>
    </nav>
    <p>© {datetime.date.today().year} jucabime</p>
    <p class="marcas" data-en="Apple, the Apple logo and App Store are trademarks of Apple Inc., registered in the U.S. and other countries.">Apple, el logotipo de Apple y App Store son marcas comerciales de Apple Inc., registradas en EE. UU. y en otros países.</p>
    <p class="marcas" data-en="Google Play and the Google Play logo are trademarks of Google LLC.">Google Play y el logotipo de Google Play son marcas de Google LLC.</p>
  </div>
</footer>
<script>
{js}
</script>
{contador()}
</body>
</html>
""", gratis


def lector_html():
    """lector.html: estático (lo mismo cada semana); los datos de cada cuento, en web/cuentos/<id>.json."""
    css = open(os.path.join(WEB, "lector.css"), encoding="utf-8").read()
    js = open(os.path.join(WEB, "lector.js"), encoding="utf-8").read()
    js = js.replace('"web/icono.jpg"', '"web/icono.jpg?v=' + version("icono.jpg") + '"')      # ([21-oct] la hoja final, también con su versión)
    v_og = hashlib.md5(open(os.path.join(WEB, "og.jpg"), "rb").read()).hexdigest()[:8]
    v_ic = version("icono.jpg"); v_180 = version("icono-180.png"); v_fav = version("favicon.png")      # ([21-oct, él: «aún no me sale el nuevo icono»] con su versión: al cambiar, el navegador lo vuelve a bajar)
    desc = "Lee y escucha los cuentos de Sumanautas con sus dibujos, en español y en inglés."
    return f"""<!doctype html>
<html lang="es" data-sitio="{SITIO}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Cuentos de Sumanautas</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#3fa9f5">
<meta name="apple-itunes-app" content="app-id={APP_ID}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Sumanautas">
<meta property="og:title" content="Cuentos de Sumanautas">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITIO}web/og.jpg?v={v_og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="es_ES">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{SITIO}web/og.jpg?v={v_og}">
<link rel="icon" type="image/png" sizes="64x64" href="web/favicon.png?v={v_fav}">
<link rel="apple-touch-icon" href="web/icono-180.png?v={v_180}">
<style>
{css}
</style>
</head>
<body>
<header class="lbarra">
  <a class="volver" href="./"><span aria-hidden="true">←</span><img src="web/icono.jpg?v={v_ic}" width="26" height="26" alt=""><span class="t">Biblioteca</span></a>
  <p class="ltitulo" id="ltitulo">Sumanautas</p>
  <div class="idioma" role="group" aria-label="Idioma">
    <button type="button" data-idioma="es" aria-pressed="true" lang="es" title="Español"><img class="bandera" src="web/bandera_es.png" alt="" width="20" height="14">ES</button>
    <button type="button" data-idioma="en" aria-pressed="false" lang="en" title="English"><img class="bandera" src="web/bandera_gb.png" alt="" width="20" height="14">EN</button>
  </div>
</header>
<main class="hojas" id="hojas"><div class="aviso"><p>Cargando el cuento…</p></div></main>
<nav class="lpie" hidden>
  <button type="button" class="flecha ant" aria-label="Página anterior">‹</button>
  <div class="centro">
    <button type="button" class="oirp" aria-pressed="false"><span class="ico" aria-hidden="true"></span><span class="txt">Escuchar</span></button>
    <span class="num" id="num" aria-live="polite"></span>
  </div>
  <button type="button" class="flecha sig" aria-label="Página siguiente">›</button>
</nav>
<template id="badge">{tiendas()}</template>
<noscript><p class="aviso">Para leer los cuentos hace falta JavaScript. <a href="./">Volver a la biblioteca</a></p></noscript>
<script>
{js}
</script>
{contador()}
</body>
</html>
"""


def cancion_html():
    """cancion.html?id=<id>[&lang=en]: estático; los datos, en web/canciones.json. Con la web en español suena en inglés y al revés."""
    css = open(os.path.join(WEB, "cancion.css"), encoding="utf-8").read()
    js = open(os.path.join(WEB, "cancion.js"), encoding="utf-8").read()
    v_og = hashlib.md5(open(os.path.join(WEB, "og.jpg"), "rb").read()).hexdigest()[:8]
    v_ic = version("icono.jpg"); v_180 = version("icono-180.png"); v_fav = version("favicon.png")
    desc = "Canciones originales para aprender inglés y español cantando, con la letra iluminándose y su traducción."
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Canciones de Sumanautas</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#3fa9f5">
<meta name="apple-itunes-app" content="app-id={APP_ID}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Sumanautas">
<meta property="og:title" content="Canciones de Sumanautas">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITIO}web/og.jpg?v={v_og}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" sizes="64x64" href="web/favicon.png?v={v_fav}">
<link rel="apple-touch-icon" href="web/icono-180.png?v={v_180}">
<style>
{css}
</style>
</head>
<body>
<header class="cbarra">
  <a class="volver" href="./#canciones"><span aria-hidden="true">←</span><img src="web/icono.jpg?v={v_ic}" width="26" height="26" alt=""><span class="t">Canciones</span></a>
  <p class="ctitulo" id="ctitulo">Sumanautas</p>
  <div class="idioma" role="group" aria-label="Idioma">
    <button type="button" data-idioma="es" aria-pressed="true" lang="es" title="Español"><img class="bandera" src="web/bandera_es.png" alt="" width="20" height="14">ES</button>
    <button type="button" data-idioma="en" aria-pressed="false" lang="en" title="English"><img class="bandera" src="web/bandera_gb.png" alt="" width="20" height="14">EN</button>
  </div>
</header>
<main class="cmain" id="cmain"><p class="aviso">Cargando la canción…</p></main>
<template id="badge">{tiendas()}</template>
<noscript><p class="aviso">Para escuchar las canciones hace falta JavaScript. <a href="./">Volver</a></p></noscript>
<script>
{js}
</script>
{contador()}
</body>
</html>
"""


# ═══════════════════ [14-dic-2026, él: «Sí, hazlo»] PÁGINAS FIJAS PARA GOOGLE (SEO) ═══════════════════
# El lector (lector.html?id=…) y las canciones (cancion.html?id=…) montan el cuento o la canción con JavaScript: para Google eran la
# MISMA página vacía («Cuentos de Sumanautas»), 72 veces. Ahora cada cuento y cada canción tiene además su página fija, con su título,
# su descripción y su texto (o su letra) escritos en el HTML:
#   · cuento/<id>.html (español) y story/<id>.html (inglés);
#   · cancion/<id>.html (web en español: cantada en inglés) y song/<id>.html (web en inglés: cantada en español).
# Es el MISMO lector (web/lector.js y web/cancion.js, con <base href="../">): la gente lo ve igual que antes; el texto escrito solo se
# ve sin JavaScript (Google lo lee de las dos formas). Más sitemap.xml (la lista para Google Search Console) y 404.html (si una página
# fija aún no se ha subido, lleva al lector de siempre). Sin cookies ni rastreo. La portada enlaza a las páginas fijas.
# OJO: estas carpetas se suben a git con index.html (SUBIR_FIJAS; genera_libro.py → publica ya las sube).
# NUNCA se tocan catalogo.json, libros/ ni canciones/: de ahí descarga el juego.
FIJAS_CUENTO = {"es": "cuento", "en": "story"}
FIJAS_CANCION = {"es": "cancion", "en": "song"}
TEMAS_CUENTOS = {"es": "cuentos", "en": "stories"}                      # [15-dic] las páginas por tema y por edad (web/temas.json)
TEMAS_CANCIONES = {"es": "aprende-ingles", "en": "learn-spanish"}       # [15-dic] las canciones por punto de gramática
SUBIR_FIJAS = ["cuento", "story", "cancion", "song", "cuentos", "stories", "aprende-ingles", "learn-spanish", "sitemap.xml", "404.html"]
PUBLICO = {   # para quién es cada cuento (descripción): es, en
    "peques": ("niños de 4 a 6 años", "children aged 4 to 6"),
    "exploradores": ("niños de 7 a 10 años", "children aged 7 to 10"),
    "aventureros": ("chicos y chicas de 11 a 15 años", "kids aged 11 to 15"),
    "maestros": ("mayores de 16 años", "readers aged 16 and up"),
}
TIPO_CUENTO = {"peques": ("Cuento infantil", "Children's story"), "exploradores": ("Cuento infantil", "Children's story"),
               "aventureros": ("Cuento juvenil", "Story for teens"), "maestros": ("Cuento corto", "Short story")}
CSS_FIJA = (".js .previo{display:none}html:not(.js) .cargando{display:none}"
            ".previo{max-width:720px;margin:0 auto;padding:18px 18px 44px;line-height:1.6}"
            ".previo h1{font-size:1.7em;line-height:1.2;margin:.2em 0 .5em}.previo h2{margin-top:1.6em}"
            ".previo img{display:block;max-width:100%;height:auto;border-radius:14px;margin:16px auto}"
            ".previo .previo-edad{font-weight:800;opacity:.75;margin:0}.previo .tiendas{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0}")
CSS_FIJA_CUENTO = "html:not(.js) body{height:auto;min-height:100vh;overflow:auto}html:not(.js) .hojas{display:block;overflow:visible}"
CSS_FIJA_CANCION = (".previo .sub{opacity:.8;margin-top:0}html:not(.js) .previo{grid-column:1/-1}"
                    ".previo-letra{padding-left:1.3em}.previo-letra li{margin:.45em 0}.previo-letra .tr{display:block;opacity:.7;font-size:.92em}")


def fija_cuento(i, idi):
    return f"{FIJAS_CUENTO[idi]}/{urllib.parse.quote(i)}.html"


def fija_cancion(i, idi):
    return f"{FIJAS_CANCION[idi]}/{urllib.parse.quote(i)}.html"


def search_console():
    """[14-dic] La etiqueta de Google Search Console para la portada: web/search-console.txt con SOLO el código de su content="…"
    (lo da Search Console al añadir la web, «Etiqueta HTML»). No pone cookies ni scripts: solo dice que la web es suya."""
    try: codigo = open(os.path.join(WEB, "search-console.txt"), encoding="utf-8").read().strip()
    except Exception: return ""
    return f'\n<meta name="google-site-verification" content="{e(codigo)}">' if re.fullmatch(r"[A-Za-z0-9_-]{20,100}", codigo or "") else ""


def valor_corto(b):
    """El valor del cuento (catalogo.json → semilla.valor), corto y en minúscula: «perseverancia, aceptar ayuda y creatividad»."""
    v = ((b.get("semilla") or {}).get("valor") or "").strip()
    v = re.split(r"\s*[:;(]\s*", v)[0].strip().rstrip(".,")
    if len(v) > 80:
        corte = v.rfind(", ", 0, 80)
        v = v[:corte] if corte > 30 else v[:80].rsplit(" ", 1)[0]
    return v[:1].lower() + v[1:] if v else ""


_TEMAS = None


def temas():
    """web/temas.json (escrito a mano): los temas de los cuentos, lo que enseña cada canción y los textos de las páginas por tema."""
    global _TEMAS
    if _TEMAS is None:
        try: _TEMAS = json.load(open(os.path.join(WEB, "temas.json"), encoding="utf-8"))
        except Exception as ex:
            aviso("sin web/temas.json (sin páginas por tema):", ex); _TEMAS = {}
    return _TEMAS


# para un cuento nuevo que aún no está en web/temas.json: su tema por las palabras de su valor (catalogo.json → semilla.valor)
REGLAS_TEMA = [("valentia", r"valent|valiente|atrev|miedo"), ("honestidad", r"verdad|honest|mentir|integridad|m[eé]rito"),
               ("perdon", r"perd[oó]n|perdonar|vengar|saber perder|segunda oportunidad"), ("paciencia", r"pacien|calma|espera"),
               ("emociones", r"celos|enfad|emoci|triste|verg[uü]enza|autoestima|guap|t[ií]mid"),
               ("responsabilidad", r"responsab|cumplir|consecuen|rumor|excusa|hacerse cargo|dar la cara"),
               ("perseverancia", r"persever|rendirse|constancia|esfuerzo|ayuda cuando|ingenio"),
               ("generosidad", r"generos|compart|gratitud|agradec|amab|ayudar|cuidar"),
               ("amistad", r"amist|amig|leal|equipo|cooper|junt"), ("empatia", r"empat|lugar del otro|respet|escuch|aparien|fuera|humill"),
               ("pensar", r"pensar|curios|observ|comprob|pregunt|humild|acusar|decidir")]


def tema_cuento(b):
    """El tema del cuento [es, en] («la generosidad», «sharing») para su título, y sus temas (claves de web/temas.json)."""
    t = (temas().get("cuentos") or {}).get(b["id"])
    if t: return t["t"], t["g"]
    valor = ((b.get("semilla") or {}).get("valor") or "").lower()
    g = [k for k, r in REGLAS_TEMA if re.search(r, valor)][:1]
    if temas(): aviso(f"cuento sin tema en web/temas.json (automático: {g or 'ninguno'} por «{valor[:60]}»): añádelo:", b["id"])
    return [valor_corto(b), ""], g


def une(titulo, resto):
    """«Tita y el pez pegajoso: cuento sobre…» o, si el título ya acaba en ! ? …, «¿Cuántos calcetines, abuelo? Canción…»."""
    return f"{titulo} {resto[:1].upper()}{resto[1:]}" if titulo[-1:] in "!?…." else f"{titulo}: {resto}"


def seo_cuento(b):
    """El título y la descripción de su página fija [es, en]. Van también en web/cuentos/<id>.json («seo»): web/lector.js los pone
    al cambiar de idioma (y en lector.html?id=…), así siempre dicen lo mismo. [15-dic] con su tema, que es lo que se busca."""
    tes, ten = b["titulo"][0], b["titulo"][1] if len(b["titulo"]) > 1 else b["titulo"][0]
    tipo, pub = TIPO_CUENTO[b["tramo"]], PUBLICO[b["tramo"]]
    (tag_es, tag_en), _ = tema_cuento(b)
    return {"t": [(une(tes, f"cuento sobre {tag_es}") if tag_es else f"{tes} · {tipo[0]}") + " | Sumanautas",
                  (une(ten, f"a story about {tag_en}") if tag_en else f"{ten} · {tipo[1]}") + " | Sumanautas"],
            "d": [une(tes, f"un cuento para {pub[0]}") + (f" sobre {tag_es}" if tag_es else "") +
                  ". Léelo y escúchalo gratis, con sus dibujos, en español e inglés.",
                  une(ten, f"a story for {pub[1]}") + (f" about {tag_en}" if tag_en else "") +
                  ". Read it and listen to it for free, with its pictures, in English and Spanish."]}


def tema_cancion(i):
    """Lo que enseña la canción [es, en]: [para la web en español, la gramática del INGLÉS; en inglés, la del ESPAÑOL]."""
    t = (temas().get("canciones") or {}).get(i)
    if not t and temas(): aviso("canción sin tema en web/temas.json: añádelo:", i)
    return t or ["inglés", "Spanish"]


def seo_cancion(c, inf):
    """El título y la descripción de cancion/<id>.html (web en español: cantada en inglés) y de song/<id>.html (web en inglés:
    cantada en español) [es, en]. Van también en web/canciones.json («seo»): web/cancion.js los pone al cambiar de canción.
    [15-dic] con lo que enseña: «canción para aprender el past simple», «Spanish song for kids to learn the preterite»."""
    tes, ten = tema_cancion(c["id"])
    aq, al = c["titulo_en"], c["titulo_es"]
    return {"t": [une(aq, f"canción {'infantil ' if inf else ''}para aprender {tes}") + " | Sumanautas",
                  une(al, f"Spanish song for {'toddlers' if inf else 'kids'} to learn {ten}") + " | Sumanautas"],
            "d": [f"«{aq}» ({al}): canción {'infantil' if inf else 'original'} para aprender inglés cantando: {tes}. La letra se ilumina "
                  "palabra a palabra, con su traducción al español. Gratis y sin anuncios.",
                  f"“{al}” ({aq}): an original Spanish song for {'toddlers' if inf else 'kids'} to learn {ten}. The lyrics light up word by "
                  "word, with an English translation. Free, with no ads."]}


def alternas(url_es, url_en):
    return (f'<link rel="alternate" hreflang="es" href="{e(SITIO + url_es)}">\n'
            f'<link rel="alternate" hreflang="en" href="{e(SITIO + url_en)}">\n'
            f'<link rel="alternate" hreflang="x-default" href="{e(SITIO + url_es)}">')


def cabeza_fija(idi, titulo, desc, url, url_es, url_en, imagen, ancho, alto, tipo, css, css_extra):
    """El <head> de una página fija: <base href="../"> (para que valgan las direcciones de siempre: web/…, libros/…, canciones/…),
    su título, descripción, canónica, idiomas (hreflang), la tarjeta para compartir con su portada, y el CSS de siempre."""
    return f"""<meta charset="utf-8">
<base href="../">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(titulo)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(SITIO + url)}">
{alternas(url_es, url_en)}
<meta name="theme-color" content="#3fa9f5">
<meta name="apple-itunes-app" content="app-id={APP_ID}">
<meta property="og:type" content="{tipo}">
<meta property="og:site_name" content="Sumanautas">
<meta property="og:url" content="{e(SITIO + url)}">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{e(SITIO + imagen)}">
<meta property="og:image:width" content="{ancho}">
<meta property="og:image:height" content="{alto}">
<meta property="og:locale" content="{'en_US' if idi == 'en' else 'es_ES'}">
<meta name="twitter:card" content="summary">
<link rel="icon" type="image/png" sizes="64x64" href="web/favicon.png?v={version('favicon.png')}">
<link rel="apple-touch-icon" href="web/icono-180.png?v={version('icono-180.png')}">
<link rel="stylesheet" href="web/{css}?v={version(css)}">
<style>{CSS_FIJA}{css_extra}</style>
<script>document.documentElement.classList.add("js")</script>"""


def botones_idioma(idi):
    return f"""<div class="idioma" role="group" aria-label="{'Language' if idi == 'en' else 'Idioma'}">
    <button type="button" data-idioma="es" aria-pressed="{str(idi == 'es').lower()}" lang="es" title="Español"><img class="bandera" src="web/bandera_es.png" alt="" width="20" height="14">ES</button>
    <button type="button" data-idioma="en" aria-pressed="{str(idi == 'en').lower()}" lang="en" title="English"><img class="bandera" src="web/bandera_gb.png" alt="" width="20" height="14">EN</button>
  </div>"""


def parrafos(t):
    return "".join(f"<p>{e(x.strip())}</p>" for x in str(t).split("\n") if x.strip())


def pagina_cuento(b, datos, idi):
    """cuento/<id>.html (es) o story/<id>.html (en): el lector de siempre (web/lector.js) con el cuento ya escrito para Google."""
    en = idi == "en"
    k = 1 if en else 0
    tit, tr, idq = datos["titulo"][k], TRAMOS[b["tramo"]], urllib.parse.quote(b["id"])
    url, url_es, url_en = fija_cuento(b["id"], idi), fija_cuento(b["id"], "es"), fija_cuento(b["id"], "en")
    cuerpo, antes = [], None
    for n, p in enumerate(datos["paginas"], 1):
        if p.get("d") and p["d"] != antes:
            alt = (f"Picture from page {n} of “{tit}”" if en else f"Dibujo de la página {n} de «{tit}»")
            cuerpo.append(f'<img src="web/paginas/{idq}/p{p["d"]}.jpg" width="600" height="800" loading="lazy" decoding="async" alt="{e(alt)}">')
            antes = p["d"]
        cuerpo.append(parrafos(p["en"] if en else p["es"]))
    if datos["entero"]:
        fin_t, fin_p = (("Did you like it?", "In Sumanautas, besides reading and listening with the words lighting up, you get questions at the "
                         "end to check you understood it, and every right answer earns you extra points. And new stories arrive every week!")
                        if en else ("¿Te ha gustado?", "En Sumanautas, además de leerlo y escucharlo con las palabras iluminándose, al final "
                                    "tienes preguntas para ver si lo has entendido bien, y cada respuesta acertada te da puntos extra. ¡Y cada "
                                    "semana llegan cuentos nuevos!"))
    else:
        fin_t, fin_p = (("Want to know what happens next?", "Read it all in Sumanautas, narrated aloud, with the words lighting up as you go "
                         "and questions at the end.") if en else
                        ("¿Quieres saber cómo sigue?", "Léelo entero en Sumanautas, narrado en voz alta, con las palabras iluminándose "
                         "al leer y preguntas al final."))
    portada = (f"Cover of “{tit}”" if en else f"Portada de «{tit}»")
    return f"""<!doctype html>
<html lang="{idi}" data-sitio="{SITIO}" data-cuento="{e(b['id'])}" data-idioma="{idi}">
<head>
{cabeza_fija(idi, datos['seo']['t'][k], datos['seo']['d'][k], url, url_es, url_en, f"web/portadas/{idq}.jpg", 480, 640, "article", "lector.css", CSS_FIJA_CUENTO)}
</head>
<body>
<header class="lbarra">
  <a class="volver" href="./{'?lang=en' if en else ''}#{idq}"><span aria-hidden="true">←</span><img src="web/icono.jpg?v={version('icono.jpg')}" width="26" height="26" alt=""><span class="t">{'Library' if en else 'Biblioteca'}</span></a>
  <p class="ltitulo" id="ltitulo">{e(tit)}</p>
  {botones_idioma(idi)}
</header>
<main class="hojas" id="hojas"><div class="aviso cargando"><p>{'Loading the story…' if en else 'Cargando el cuento…'}</p></div>
<article class="previo" lang="{idi}">
  <p class="previo-edad">{e(tr[1] + ' · ' + tr[3] if en else tr[0] + ' · ' + tr[2])}</p>
  <h1>{e(tit)}</h1>
  <img src="web/portadas/{idq}.jpg" width="480" height="640" loading="lazy" decoding="async" alt="{e(portada)}">
  {''.join(cuerpo)}
  <h2>{e(fin_t)}</h2>
  <p>{e(fin_p)}</p>
  {tiendas_en(idi)}
  <p>{'More stories about' if en else 'Más cuentos sobre'}: {enlaces_tema(b, idi)}</p>
  <p><a href="./{'?lang=en' if en else ''}">{'See all the Sumanautas stories' if en else 'Ver todos los cuentos de Sumanautas'}</a></p>
</article></main>
<nav class="lpie" hidden>
  <button type="button" class="flecha ant" aria-label="{'Previous page' if en else 'Página anterior'}">‹</button>
  <div class="centro">
    <button type="button" class="oirp" aria-pressed="false"><span class="ico" aria-hidden="true"></span><span class="txt">{'Listen' if en else 'Escuchar'}</span></button>
    <span class="num" id="num" aria-live="polite"></span>
  </div>
  <button type="button" class="flecha sig" aria-label="{'Next page' if en else 'Página siguiente'}">›</button>
</nav>
<template id="badge">{tiendas()}</template>
<script src="web/lector.js?v={version('lector.js')}"></script>
{contador()}
</body>
</html>
"""


def pagina_cancion(c, idi):
    """cancion/<id>.html (web en español: cantada en inglés) o song/<id>.html (web en inglés: cantada en español): la página de
    siempre (web/cancion.js) con la letra y su traducción ya escritas para Google."""
    x, en = c["_x"], idi == "en"
    k, m = (1, "es") if en else (0, "en")                      # m: el idioma en que se canta (el CONTRARIO al de la web)
    tit, trad = (c["titulo_es"], c["titulo_en"]) if m == "es" else (c["titulo_en"], c["titulo_es"])
    idq = urllib.parse.quote(c["id"])
    url, url_es, url_en = fija_cancion(c["id"], idi), fija_cancion(c["id"], "es"), fija_cancion(c["id"], "en")
    letra, otra = x[m]["l"], x["en" if m == "es" else "es"]["l"]
    lineas = "".join(f'<li>{e(ln[0])}<span class="tr" lang="{idi}">{e(ln[3] or (otra[i] if i < len(otra) else ln)[0])}</span></li>'
                     for i, ln in enumerate(letra))
    tema = tema_cancion(c["id"])[1 if en else 0]
    sobre = (f"{'Toddler song (ages 1 to 3)' if c.get('_inf') else 'Original song'} to learn {tema}, sung in Spanish · lyrics and English translation"
             if en else f"Canción {'infantil (de 1 a 3 años) ' if c.get('_inf') else ''}para aprender {tema}, cantada en inglés · letra y traducción al español")
    return f"""<!doctype html>
<html lang="{idi}" data-sitio="{SITIO}" data-cancion="{e(c['id'])}" data-idioma="{idi}">
<head>
{cabeza_fija(idi, x['seo']['t'][k], x['seo']['d'][k], url, url_es, url_en, f"web/canciones/{idq}.jpg", 480, 480, "music.song", "cancion.css", CSS_FIJA_CANCION)}
</head>
<body>
<header class="cbarra">
  <a class="volver" href="./{'?lang=en' if en else ''}#canciones"><span aria-hidden="true">←</span><img src="web/icono.jpg?v={version('icono.jpg')}" width="26" height="26" alt=""><span class="t">{'Songs' if en else 'Canciones'}</span></a>
  <p class="ctitulo" id="ctitulo">{e(tit)}</p>
  {botones_idioma(idi)}
</header>
<main class="cmain" id="cmain"><p class="aviso cargando">{'Loading the song…' if en else 'Cargando la canción…'}</p>
<article class="previo" lang="{idi}">
  <img src="web/canciones/{idq}.jpg" width="480" height="480" loading="lazy" decoding="async" alt="">
  <h1 lang="{m}">{e(tit)}</h1>
  <p class="sub">{e(trad)}</p>
  <p>{e(sobre)}</p>
  <ol class="previo-letra" lang="{m}">{lineas}</ol>
  {tiendas_en(idi)}
  <p><a href="{url_canciones(idi)}">{'More Spanish songs for kids, by grammar topic' if en else 'Más canciones para aprender inglés, por gramática'}</a></p>
</article></main>
<template id="badge">{tiendas()}</template>
<script src="web/cancion.js?v={version('cancion.js')}"></script>
{contador()}
</body>
</html>
"""


# ── [15-dic-2026, él: «¿cómo seguimos para salir en Google?»] PÁGINAS POR TEMA, POR EDAD Y POR GRAMÁTICA ──
# Nadie busca «El castor que medía a mordiscos», pero sí «cuento sobre no rendirse» o «canción para aprender el past simple». Cada
# tema tiene su página en español e inglés, con una introducción escrita a mano (web/temas.json) y sus cuentos o canciones.
CSS_TEMA = (".idioma a{display:inline-flex;align-items:center;gap:6px;color:#fff;font:900 14px/1 var(--f-titulo);min-width:44px;min-height:36px;"
            "padding:0 12px;border-radius:999px;text-decoration:none;box-sizing:border-box}.idioma a[aria-current]{background:#fff;color:var(--cielo-osc)}"
            ".tema-cab{text-align:center;max-width:860px;margin:0 auto;padding:10px 0 28px}.migas{font:800 15px/1.3 var(--f-titulo);margin:14px 0 8px}"
            ".migas a{color:#fff}.tema-cab h1{font:900 clamp(30px,6vw,54px)/1.08 var(--f-titulo);margin:6px 0 16px;text-wrap:balance;"
            "text-shadow:0 3px 0 rgba(10,40,100,.22)}.tema-intro{font-size:clamp(16px,2vw,19px);line-height:1.6;margin:0 auto 20px;max-width:760px}"
            ".tema-cab .tiendas{display:flex;flex-wrap:wrap;justify-content:center;gap:12px}.cuenta{font:900 clamp(20px,3vw,26px)/1.2 var(--f-titulo);"
            "margin:8px 0 18px;text-align:center}.sobre{margin:0;font:800 15px/1.3 var(--f-titulo);color:var(--cielo-osc)}.cancion .tema{margin:10px 6px 0;"
            "font:900 16px/1.25 var(--f-titulo);color:var(--cielo-osc);min-height:2.5em;display:flex;align-items:center;justify-content:center;text-align:center}"
            ".cancion .tema+h3{margin-top:4px;font-size:16px}.temas-sec{margin:44px 0 0;text-align:center}.temas-sec h2{font:900 clamp(22px,3.6vw,30px)/1.2 var(--f-titulo);"
            "margin:0 0 14px}.tarjetas-tema{list-style:none;margin:0;padding:0;display:grid;gap:14px;grid-template-columns:repeat(auto-fill,minmax(230px,1fr))}"
            ".tarjetas-tema a{display:flex;flex-direction:column;gap:4px;background:#fff;border-radius:18px;padding:16px 18px;box-shadow:var(--sombra);"
            "text-decoration:none;color:var(--tinta);text-align:left;border:2px solid transparent;height:100%;box-sizing:border-box}"
            ".tarjetas-tema a:hover{border-color:var(--cielo)}.tarjetas-tema b{font:900 18px/1.2 var(--f-titulo)}.tarjetas-tema span{color:var(--tinta-2);font-size:14.5px}")
JS_TEMA = """(function(){var a=new Audio(),s=null;a.preload="none";
function et(b,t,on){var x=b.querySelector(".txt");if(x)x.textContent=t;b.classList.toggle("sonando",on);b.setAttribute("aria-pressed",String(on));}
function para(){if(s)et(s,s.dataset.oir,false);s=null;try{a.pause();a.currentTime=0}catch(e){}}
document.addEventListener("click",function(e){var b=e.target.closest?e.target.closest(".oir"):null;if(!b)return;if(s===b){para();return}
para();s=b;et(b,b.dataset.parar,true);a.src=b.dataset.audio;var p=a.play();if(p&&p.catch)p.catch(function(){para()});});
a.addEventListener("ended",para);a.addEventListener("error",function(){if(s)para()});
var g=document.querySelector("a.googleplay");if(g&&/Android/i.test(navigator.userAgent))[].forEach.call(document.querySelectorAll("a.leer"),function(x){x.href=g.href});})();"""


def url_tema(k, idi):
    """cuentos/sobre-la-valentia.html, stories/about-courage.html…; "" = el índice (cuentos/, stories/)."""
    t = temas().get("temas", {}).get(k) or temas().get("edades", {}).get(k) or (temas().get("dormir") if k == "dormir" else None)
    return f"{TEMAS_CUENTOS[idi]}/" + (f"{t['u'][0 if idi == 'es' else 1]}.html" if t else "")


def url_canciones(idi, peques=False):
    u = temas().get("canciones_peques", {}).get("u", ["", ""])[0 if idi == "es" else 1]
    return f"{TEMAS_CANCIONES[idi]}/" + (f"{u}.html" if peques and u else "")


def nombre_tema(k, idi):
    n = 0 if idi == "es" else 1
    return (temas().get("temas", {}).get(k) or temas().get("edades", {}).get(k) or temas().get("dormir") or {}).get("c", ["", ""])[n]


def enlaces_tema(b, idi):
    _, g = tema_cuento(b)
    n = 0 if idi == "es" else 1
    e1 = [f'<a href="{url_tema(k, idi)}">{e(temas()["temas"][k]["n"][n])}</a>' for k in g if k in temas().get("temas", {})]
    e1.append(f'<a href="{url_tema(b["tramo"], idi)}">{e(nombre_tema(b["tramo"], idi).lower() if idi == "es" else nombre_tema(b["tramo"], idi))}</a>')
    return " · ".join(e1)


def palabras(datos, idi): return sum(len(re.findall(r"\S+", p["en"] if idi == "en" else p["es"])) for p in datos["paginas"])


def minutos(datos, idi): return max(1, round(palabras(datos, idi) / 140))


def tarjeta_tema(b, idi):
    """La tarjeta de un cuento en su página por tema (como la de la portada, ya en su idioma)."""
    en = idi == "en"; k = 1 if en else 0
    tr, idq = TRAMOS[b["tramo"]], urllib.parse.quote(b["id"])
    tit, (tag, _g) = b["_datos"]["titulo"][k], tema_cuento(b)
    url, m = fija_cuento(b["id"], idi), minutos(b["_datos"], idi)
    oir = ""
    if f"{idi}_p1.mp3" in b.get("archivos", []):
        oir = (f'<button type="button" class="oir" aria-pressed="false" data-audio="libros/{idq}/{idi}_p1.mp3" data-oir="{"Listen" if en else "Escuchar"}" '
               f'data-parar="{"Stop" if en else "Parar"}"><span class="ico" aria-hidden="true"></span><span class="txt">{"Listen" if en else "Escuchar"}</span></button>')
    return f"""
    <li class="cuento t-{b['tramo']}">
      <a class="tapa" href="{url}"><img src="web/portadas/{idq}.jpg" width="480" height="640" loading="lazy" decoding="async" alt="{e(('Cover of “%s”' if en else 'Portada de «%s»') % tit)}"></a>
      <div class="info">
        <p class="edad">{e(tr[3] if en else tr[2])} · {m} min</p>
        <h3><a href="{url}">{e(tit)}</a></h3>
        {f'<p class="sobre">{e(("About " if en else "Sobre ") + tag[k])}</p>' if tag[k] else ''}
        <p class="trozo">{e(b['_trozo_en'] if en else b['_trozo_es'])}</p>
      </div>
      <div class="botones"><div class="fila">{oir}<a class="leer-l" href="{url}"><span class="libro" aria-hidden="true"></span><span>{'Read' if en else 'Leer'}</span></a></div></div>
    </li>"""


def tarjeta_gramatica(c, idi):
    en = idi == "en"; tema = tema_cancion(c["id"])[1 if en else 0]
    tit, sub = (c["titulo_es"], c["titulo_en"]) if en else (c["titulo_en"], c["titulo_es"])
    url, idq = fija_cancion(c["id"], idi), urllib.parse.quote(c["id"])
    return f"""
    <li class="cancion">
      <a class="tapa-c" href="{url}"><img src="web/canciones/{idq}.jpg" width="480" height="480" loading="lazy" decoding="async" alt=""></a>
      <p class="tema">{e(tema[:1].upper() + tema[1:])}</p>
      <h3><a href="{url}">{e(tit)}</a></h3>
      <p class="sub">{e(sub)}</p>
    </li>"""


def tarjetas_enlace(filas):
    return '<ul class="tarjetas-tema">' + "".join(f'<li><a href="{u}"><b>{e(t)}</b><span>{e(s)}</span></a></li>' for u, t, s in filas) + "</ul>"


def otros_temas(idi, cuentas, menos=""):
    """Al final de cada página: los demás temas, las edades, los cortos y las canciones."""
    en = idi == "en"
    n = lambda c: (f"{c} stor{'y' if c == 1 else 'ies'}" if en else f"{c} cuento{'' if c == 1 else 's'}")
    f1 = [(url_tema(k, idi), nombre_tema(k, idi), n(cuentas[k])) for k in temas()["temas"] if k != menos and cuentas.get(k)]
    f2 = [(url_tema("dormir", idi), nombre_tema("dormir", idi), n(cuentas["dormir"]))] if menos != "dormir" and cuentas.get("dormir") else []
    f2 += [(url_tema(k, idi), nombre_tema(k, idi), n(cuentas[k])) for k in temas()["edades"] if k != menos and cuentas.get(k)]
    f3 = [(url_canciones(idi), temas()["canciones_indice"]["c"][1 if en else 0], "By grammar topic, with lyrics" if en else "Por gramática, con la letra"),
          (url_canciones(idi, True), temas()["canciones_peques"]["c"][1 if en else 0], "Greetings, colors, animals…" if en else "Saludos, colores, animales…")]
    return (f'<section class="temas-sec"><h2>{"Stories by topic" if en else "Cuentos por tema"}</h2>{tarjetas_enlace(f1)}</section>'
            f'<section class="temas-sec"><h2>{"By age, and for bedtime" if en else "Por edad y para dormir"}</h2>{tarjetas_enlace(f2)}</section>'
            f'<section class="temas-sec"><h2>{"Songs to learn Spanish" if en else "Canciones para aprender inglés"}</h2>{tarjetas_enlace(f3)}</section>')


def pagina_tema(idi, url_es, url_en, titulo, desc, h1, intro, miga, cuenta, cuerpo, final, imagen="web/og.jpg", tam=(1200, 630)):
    """La plantilla de las páginas por tema, edad y gramática: la cabecera y el pie de la portada, en su idioma."""
    en = idi == "en"
    url = url_en if en else url_es
    bandera = lambda i, act: (f'<a href="{url_es if i == "es" else url_en}" lang="{i}" hreflang="{i}"{" aria-current=" + chr(34) + "page" + chr(34) if act else ""}>'
                              f'<img class="bandera" src="web/bandera_{"es" if i == "es" else "gb"}.png" alt="" width="20" height="14">{i.upper()}</a>')
    return f"""<!doctype html>
<html lang="{idi}">
<head>
{cabeza_fija(idi, titulo, desc, url, url_es, url_en, imagen, tam[0], tam[1], "website", "estilo.css", CSS_TEMA)}
</head>
<body>
<header class="cielo">
  <div class="envoltorio">
    <nav class="barra" aria-label="Sumanautas">
      <a class="marca" href="./{'?lang=en' if en else ''}"><img src="web/icono.jpg?v={version('icono.jpg')}" width="38" height="38" alt="">Sumanautas</a>
      <a class="web" href="{JUCABIME}">jucabime.com</a>
      <div class="idioma" role="group" aria-label="{'Language' if en else 'Idioma'}">{bandera('es', not en)}{bandera('en', en)}</div>
    </nav>
    <div class="tema-cab">
      <p class="migas"><a href="./{'?lang=en' if en else ''}">Sumanautas</a> › {miga}</p>
      <h1>{e(h1)}</h1>
      <p class="tema-intro">{e(intro)}</p>
      {tiendas_en(idi)}
    </div>
  </div>
  <svg class="ola" viewBox="0 0 1440 56" preserveAspectRatio="none" aria-hidden="true" focusable="false"><path fill="#fff8ec" d="M0 30C240 66 480 2 720 22s480 30 720 2V56H0Z"/></svg>
</header>
<main class="biblioteca envoltorio">
  {f'<h2 class="cuenta">{e(cuenta)}</h2>' if cuenta else ''}
  {cuerpo}
  {final}
  <section class="ganas" aria-labelledby="h-ganas">
    <h2 id="h-ganas">{'And in the game, even more!' if en else '¡Y en el juego, mucho más!'}</h2>
    <p>{'In Sumanautas every story is narrated aloud with the words lighting up as you go and questions at the end, inside a 3D adventure full of things to learn. And new stories arrive every week!' if en else 'En Sumanautas cada cuento se lee narrado en voz alta, con las palabras iluminándose al leer y preguntas al final, dentro de una aventura en 3D llena de cosas que aprender. ¡Y cada semana llegan cuentos nuevos!'}</p>
    {tiendas_en(idi)}
  </section>
</main>
<footer class="pie">
  <div class="envoltorio">
    <nav aria-label="{'Links' if en else 'Enlaces'}">
      <a href="{JUCABIME}">jucabime.com</a>
      <a href="{APP_STORE}" rel="noopener">{'Sumanautas on the App Store' if en else 'Sumanautas en el App Store'}</a>
      <a href="{GOOGLE_PLAY}" rel="noopener">{'Sumanautas on Google Play' if en else 'Sumanautas en Google Play'}</a>
      <a href="privacidad.html">{'Privacy' if en else 'Privacidad'}</a>
      <a href="soporte.html">{'Support' if en else 'Soporte'}</a>
    </nav>
    <p>© {datetime.date.today().year} jucabime</p>
    <p class="marcas">{'Apple, the Apple logo and App Store are trademarks of Apple Inc., registered in the U.S. and other countries.' if en else 'Apple, el logotipo de Apple y App Store son marcas comerciales de Apple Inc., registradas en EE. UU. y en otros países.'}</p>
    <p class="marcas">{'Google Play and the Google Play logo are trademarks of Google LLC.' if en else 'Google Play y el logotipo de Google Play son marcas de Google LLC.'}</p>
  </div>
</footer>
<script>{JS_TEMA}</script>
{contador()}
</body>
</html>
"""


def paginas_temas(libros, lista_c):
    """{ruta: html} de cuentos/ y stories/ (índice, temas, edades y cortos para dormir) y de aprende-ingles/ y learn-spanish/."""
    T = temas()
    if not T.get("temas"): return {}
    por_orden = sorted(libros, key=lambda b: palabras(b["_datos"], "es"))          # los más cortos primero
    grupos = {k: [b for b in por_orden if k in tema_cuento(b)[1]] for k in T["temas"]}
    grupos.update({k: [b for b in por_orden if b["tramo"] == k] for k in T["edades"]})
    grupos["dormir"] = [b for b in por_orden if palabras(b["_datos"], "es") <= 700]
    cuentas = {k: len(v) for k, v in grupos.items()}
    out = {}
    for idi in ("es", "en"):
        en = idi == "en"; n = 1 if en else 0
        miga_c = f'<a href="{url_tema("", idi)}">{"Stories" if en else "Cuentos"}</a>'
        for k, libs in grupos.items():
            if not libs: continue
            mins = [minutos(b["_datos"], idi) for b in libs]; a, z = min(mins), max(mins)
            rango = (f"{a} to {z} minutes" if a != z else f"{a} minute{'' if a == 1 else 's'}") if en else (f"de {a} a {z} minutos" if a != z else f"de {a} minuto{'' if a == 1 else 's'}")
            N = len(libs); t = T["temas"].get(k) or T["edades"].get(k) or T["dormir"]
            if k in T["temas"]:
                h1 = f"Stories for kids about {t['n'][1]}" if en else f"Cuentos para niños sobre {t['n'][0]}"
                tit = f"{h1}, free with audio | Sumanautas" if en else f"{h1}, gratis y con audio | Sumanautas"
                desc = (f"{N} short stories about {t['n'][1]} to read and listen to for free, with pictures, in English and Spanish: {rango}, for every age."
                        if en else f"{N} cuentos cortos sobre {t['n'][0]} para leer y escuchar gratis, con dibujos, en español e inglés: {rango}, para todas las edades.")
            elif k in T["edades"]:
                h1 = f"Stories {t['t'][1]}" if en else f"Cuentos {t['t'][0]}"
                tit = f"{h1}, free with audio | Sumanautas" if en else f"{h1}, gratis y con audio | Sumanautas"
                desc = (f"{N} stories {t['t'][1]} to read and listen to for free, {rango} long, with pictures, in English and Spanish."
                        if en else f"{N} cuentos {t['t'][0]} para leer y escuchar gratis, {rango}, con dibujos, en español e inglés.")
            else:
                h1 = "Short bedtime stories" if en else "Cuentos cortos para dormir"
                tit = f"{h1}, {rango}, free | Sumanautas" if en else f"{h1}, {rango}, gratis | Sumanautas"
                desc = (f"{N} short bedtime stories, {rango} long, to read or to listen to with the lights off. Free, in English and Spanish."
                        if en else f"{N} cuentos cortos para dormir, {rango}, para leer o escuchar con la luz apagada. Gratis, en español e inglés.")
            cuenta = (f"{N} stor{'y' if N == 1 else 'ies'} · {rango}" if en else f"{N} cuento{'' if N == 1 else 's'} · {rango}")
            out[url_tema(k, idi)] = pagina_tema(idi, url_tema(k, "es"), url_tema(k, "en"), tit, desc, h1, t["i"][n], miga_c, cuenta,
                                                '<ul class="cuentos">' + "".join(tarjeta_tema(b, idi) for b in libs) + "\n  </ul>", otros_temas(idi, cuentas, k),
                                                f"web/portadas/{urllib.parse.quote(libs[0]['id'])}.jpg", (480, 640))
        h1 = "Stories for kids, by topic and by age" if en else "Cuentos para niños, por tema y por edad"
        out[url_tema("", idi) + "index.html"] = pagina_tema(
            idi, url_tema("", "es"), url_tema("", "en"), f"{h1} | Sumanautas",
            (f"{len(libros)} free stories for kids, sorted by topic (courage, honesty, friendship…), by age and by length, to read and listen to in English and Spanish."
             if en else f"{len(libros)} cuentos gratis para niños, por tema (la valentía, la honestidad, la amistad…), por edad y por duración, para leer y escuchar en español e inglés."),
            h1, T["indice"]["i"][n], "Stories" if en else "Cuentos", "", "", otros_temas(idi, cuentas))
        gram = [c for c in lista_c if not c.get("_inf")]; peq = [c for c in lista_c if c.get("_inf")]
        gram = sorted(gram, key=lambda c: c["id"])
        miga_i = f'<a href="{url_canciones(idi)}">{"Spanish songs" if en else "Canciones en inglés"}</a>'
        for es_peq, lista in ((False, gram), (True, peq)):
            if not lista: continue
            t = T["canciones_peques" if es_peq else "canciones_indice"]
            h1 = t["c"][n]; N = len(lista)
            if es_peq:
                tit = f"{h1}, free with lyrics | Sumanautas" if en else f"{h1}, gratis y con letra | Sumanautas"
                desc = (f"{N} free songs in Spanish for toddlers: greetings, body parts, colors, animals… With lyrics and English translation." if en
                        else f"{N} canciones gratis en inglés para niños de 1 a 3 años: saludos, el cuerpo, los colores, los animales… Con letra y traducción.")
            else:
                tit = "Free Spanish songs for kids, by grammar topic | Sumanautas" if en else "Canciones para aprender inglés, por gramática | Sumanautas"
                desc = (f"{N} free, original songs in Spanish for kids, one per grammar point: preterite, ser vs. estar, gustar… With lyrics and English translation." if en
                        else f"{N} canciones originales para aprender inglés, una por punto de gramática: past simple, comparativos, present perfect… Con letra y traducción, gratis.")
            cuenta = f"{N} songs, with lyrics and translation" if en else f"{N} canciones, con letra y traducción"
            ruta = url_canciones(idi, es_peq)
            out[ruta + ("index.html" if ruta.endswith("/") else "")] = pagina_tema(
                idi, url_canciones("es", es_peq), url_canciones("en", es_peq), tit, desc, h1, t["i"][n], ("Spanish songs" if en else "Canciones en inglés") if not es_peq else miga_i,
                cuenta, '<ul class="lista-canciones">' + "".join(tarjeta_gramatica(c, idi) for c in lista) + "\n  </ul>", otros_temas(idi, cuentas),
                f"web/canciones/{urllib.parse.quote(lista[0]['id'])}.jpg", (480, 480))
    return out


def paginas_fijas(libros, lista_c):
    """Escribe cuento/, story/, cancion/ y song/ (solo lo que cambia) y quita las de cuentos o canciones que ya no están."""
    quiere = {}
    for b in libros:
        for idi in ("es", "en"): quiere[fija_cuento(b["id"], idi)] = pagina_cuento(b, b["_datos"], idi)
    for c in lista_c:
        for idi in ("es", "en"): quiere[fija_cancion(c["id"], idi)] = pagina_cancion(c, idi)
    quiere.update(paginas_temas(libros, lista_c))
    cambiadas = 0
    for ruta, texto in quiere.items():
        f = os.path.join(BIB, urllib.parse.unquote(ruta))
        os.makedirs(os.path.dirname(f), exist_ok=True)
        cambiadas += escribe_si_cambia(f, texto)
    for carpeta in list(FIJAS_CUENTO.values()) + list(FIJAS_CANCION.values()) + list(TEMAS_CUENTOS.values()) + list(TEMAS_CANCIONES.values()):
        for f in glob.glob(os.path.join(BIB, carpeta, "*.html")):
            if f"{carpeta}/{urllib.parse.quote(os.path.basename(f)[:-5])}.html" not in quiere:
                os.remove(f); print("  fuera:", os.path.relpath(f, BIB))
    return len(quiere), cambiadas


def sitemap(libros, lista_c, actualizado):
    """sitemap.xml: la lista de todas las páginas para Google (se le da en Search Console), con su otro idioma (hreflang)."""
    filas = [f"  <url><loc>{SITIO}</loc>" + (f"<lastmod>{actualizado[:10]}</lastmod>" if es_fecha(actualizado) else "") + "</url>"]
    def par(u_es, u_en):
        alt = "".join(f'<xhtml:link rel="alternate" hreflang="{h}" href="{e(SITIO + u)}"/>' for h, u in (("es", u_es), ("en", u_en), ("x-default", u_es)))
        return [f"  <url><loc>{e(SITIO + u)}</loc>{alt}</url>" for u in (u_es, u_en)]
    for b in libros: filas += par(fija_cuento(b["id"], "es"), fija_cuento(b["id"], "en"))
    for c in lista_c: filas += par(fija_cancion(c["id"], "es"), fija_cancion(c["id"], "en"))
    if temas().get("temas"):
        usados = {k for b in libros for k in tema_cuento(b)[1]}
        for k in [""] + [k for k in temas()["temas"] if k in usados] + [k for k in temas()["edades"] if any(b["tramo"] == k for b in libros)] + ["dormir"]:
            filas += par(url_tema(k, "es"), url_tema(k, "en"))
        if lista_c: filas += par(url_canciones("es"), url_canciones("en")) + par(url_canciones("es", True), url_canciones("en", True))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(filas) + "\n</urlset>\n")


PAGINA_404 = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Página no encontrada · Sumanautas</title>
<script>
/* [14-dic] Si la página fija de un cuento o una canción aún no se ha subido, se abre con el lector de siempre */
(function () {
  var m = location.pathname.match(/^(.*\\/)(cuento|story|cancion|song)\\/([a-z0-9-]{1,120})\\.html$/);
  if (!m) {
    m = location.pathname.match(/^(.*\\/)(cuentos|stories|aprende-ingles|learn-spanish)\\//);      // [15-dic] una página por tema: a la portada
    if (m) location.replace(m[1] + (m[2] === "stories" || m[2] === "learn-spanish" ? "?lang=en" : ""));
    return;
  }
  var en = m[2] === "story" || m[2] === "song";
  location.replace(m[1] + (m[2] === "cuento" || m[2] === "story" ? "lector.html" : "cancion.html") + "?id=" + m[3] + (en ? "&lang=en" : "") + location.hash);
})();
</script>
<style>body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;font:18px/1.5 system-ui,sans-serif;background:#fff8ec;color:#26324a;text-align:center;padding:24px;box-sizing:border-box}a{color:#1f6fd1;font-weight:700}</style>
</head>
<body>
<main>
<h1>No encontramos esta página</h1>
<p><a href="@SITIO@">Ver los cuentos y canciones de Sumanautas</a></p>
<p lang="en"><a href="@SITIO@?lang=en">See the Sumanautas stories and songs</a></p>
</main>
</body>
</html>
"""


def pagina_404():
    return PAGINA_404.replace("@SITIO@", SITIO)


def main():
    cat = json.load(open(os.path.join(BIB, "catalogo.json"), encoding="utf-8"))
    os.makedirs(os.path.join(WEB, "portadas"), exist_ok=True)
    libros, nuevas, dibujos_nuevos, dibujos_usados = [], 0, 0, {}
    lista_enteros = enteros()
    for d in ("cuentos", "paginas"): os.makedirs(os.path.join(WEB, d), exist_ok=True)
    for b in cat["libros"]:
        d = os.path.join(BIB, "libros", b["id"])
        if b.get("tramo") not in TRAMOS: aviso("tramo desconocido, no sale:", b["id"]); continue
        try: lj = json.load(open(os.path.join(d, "libro.json"), encoding="utf-8"))
        except Exception as ex: aviso("sin libro.json, no sale:", b["id"], ex); continue
        if not os.path.exists(os.path.join(d, "portada.jpg")): aviso("sin portada, no sale:", b["id"]); continue
        p1 = (lj.get("paginas") or [{}])[0]
        b = dict(b, _trozo_es=trozo(p1.get("es", "")), _trozo_en=trozo(p1.get("en", "") or p1.get("es", "")))
        nuevas += miniatura(os.path.join(d, "portada.jpg"), os.path.join(WEB, "portadas", b["id"] + ".jpg"))
        b["_entero"] = TODO_GRATIS or b["id"] in lista_enteros      # [5-dic] TODO_GRATIS: todos enteros
        datos = b["_datos"] = datos_lector(b, lj, b["_entero"])
        escribe_si_cambia(os.path.join(WEB, "cuentos", b["id"] + ".json"), json.dumps(datos, ensure_ascii=False, separators=(",", ":")) + "\n")
        dp = os.path.join(WEB, "paginas", b["id"])
        os.makedirs(dp, exist_ok=True)
        usados = {f"p{p['d']}.jpg" for p in datos["paginas"] if p["d"]}
        for f in sorted(usados): dibujos_nuevos += dibujo_web(os.path.join(d, f), os.path.join(dp, f))
        dibujos_usados[b["id"]] = usados
        libros.append(b)
    if not libros: sys.exit("no hay libros en el catálogo")
    ids = {b["id"] for b in libros}
    for f in glob.glob(os.path.join(WEB, "portadas", "*.jpg")) + glob.glob(os.path.join(WEB, "cuentos", "*.json")):   # de libros que ya no están
        if os.path.splitext(os.path.basename(f))[0] not in ids: os.remove(f); print("  fuera:", os.path.relpath(f, WEB))
    for dp in glob.glob(os.path.join(WEB, "paginas", "*")):
        for f in glob.glob(os.path.join(dp, "*")):                  # dibujos que ya no se enseñan (libro fuera, o dibujos cambiados)
            if os.path.basename(f) not in dibujos_usados.get(os.path.basename(dp), set()): os.remove(f)
        if not os.listdir(dp): os.rmdir(dp)
    # los más nuevos primero (como la Librería del juego); en cada tanda, de peques a maestros
    libros.sort(key=lambda b: (b["titulo"][0].lower()))
    libros.sort(key=lambda b: ORDEN_TRAMO.index(b["tramo"]))
    libros.sort(key=orden, reverse=True)
    hechos = iconos() + capturas()
    og(libros, len(libros))
    lista_c = canciones()
    texto, gratis = pagina(libros, cat.get("actualizado", ""), lista_c)
    tmp = os.path.join(BIB, "index.html.tmp")
    with open(tmp, "w", encoding="utf-8") as f: f.write(texto)
    os.replace(tmp, os.path.join(BIB, "index.html"))
    escribe_si_cambia(os.path.join(BIB, "lector.html"), lector_html())
    if lista_c: escribe_si_cambia(os.path.join(BIB, "cancion.html"), cancion_html())
    n_fijas, fijas_nuevas = paginas_fijas(libros, lista_c)
    escribe_si_cambia(os.path.join(BIB, "sitemap.xml"), sitemap(libros, lista_c, cat.get("actualizado", "")))
    escribe_si_cambia(os.path.join(BIB, "404.html"), pagina_404())
    kb = lambda ps: sum(os.path.getsize(p) for p in ps) / 1024
    port = glob.glob(os.path.join(WEB, "portadas", "*.jpg"))
    caps = glob.glob(os.path.join(WEB, "capturas", "*.jpg"))
    pags = glob.glob(os.path.join(WEB, "paginas", "*", "*.jpg"))
    jsons = glob.glob(os.path.join(WEB, "cuentos", "*.json"))
    n_ent = sum(1 for b in libros if b["_entero"])
    print(f"web: {len(libros)} cuentos ({gratis} incluidos en el juego) · lector: {n_ent} enteros y {len(libros) - n_ent} con muestra de {MUESTRA} páginas"
          f" · miniaturas nuevas: {nuevas} · dibujos nuevos: {dibujos_nuevos}" + (f" · creados: {', '.join(hechos)}" if hechos else ""))
    if lista_c: print(f"  canciones: {len(lista_c)} ({sum(1 for c in lista_c if c['_entera'])} enteras, {sum(1 for c in lista_c if not c['_entera'])} con muestra del 10 %)")
    print(f"  lector.html {kb([os.path.join(BIB, 'lector.html')]):.0f} KB · dibujos {kb(pags) / 1024:.1f} MB ({len(pags)}) · "
          f"datos {kb(jsons):.0f} KB ({len(jsons)})")
    print(f"  index.html {kb([os.path.join(BIB, 'index.html')]):.0f} KB · portadas {kb(port):.0f} KB ({len(port)}) · "
          f"capturas {kb(caps):.0f} KB · icono {kb([os.path.join(WEB, 'icono.jpg')]):.0f} KB · og.jpg {kb([os.path.join(WEB, 'og.jpg')]):.0f} KB")
    print(f"  páginas fijas para Google: {n_fijas} ({fijas_nuevas} nuevas o cambiadas) · sitemap.xml · 404.html")
    try:
        r = subprocess.run(["git", "-C", BIB, "status", "--porcelain", "--", *SUBIR_FIJAS], capture_output=True, text=True, timeout=30)
        pend = [l for l in r.stdout.splitlines() if l.strip()]
        if pend: print(f"  pendientes de git: {len(pend)} (súbelos con index.html: git add {' '.join(SUBIR_FIJAS)})")
    except Exception: pass


if __name__ == "__main__":
    main()
