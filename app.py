import base64
import inspect
import os
import random
from pathlib import Path

import streamlit as st

# ======================================================================
#  EL DEBATE DE SALAMANCA  ·  RPG de texto teológico (año 1499)
#  v6 · pool de 6 disputas · 3 al azar · opciones barajadas
#       barra sticky · soundtrack en bucle continuo · cachés con TTL
# ======================================================================

st.set_page_config(
    page_title="El Debate de Salamanca",
    page_icon="📜",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ----------------------------------------------------------------------
#  CONFIGURACIÓN
# ----------------------------------------------------------------------
PREGUNTAS_POR_PARTIDA = 3

IMAGEN_INICIO = "salamanca.jpg"    # fondo a pantalla completa
IMAGEN_FINAL = "maestro.jpg"       # veredicto del maestro
IMAGEN_FUERA = "maestro.jpg"       # comodín si falta la imagen de una disputa

CARPETA_SONIDO = "sounds"                 # carpeta del soundtrack
ARCHIVO_SONIDO = "soundtrack.mp3"         # pista principal
SONIDO_AUTOSTART = True                   # arranca tras el primer clic del jugador
SONIDO_BUCLE = True                       # el claustro nunca queda en silencio

FORMATOS_AUDIO = {
    ".mp3": "audio/mpeg",
    ".wav": "audio/wav",
    ".ogg": "audio/ogg",
    ".m4a": "audio/mp4",
    ".flac": "audio/flac",
}

# ----------------------------------------------------------------------
#  ESTILO · pergamino medieval, tinta dorada, noche de Salamanca
# ----------------------------------------------------------------------
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@400;500;600;700&family=EB+Garamond:ital,wght@0,400;0,500;1,400&display=swap');

.stApp {
    background-color: #120d08;
    background-image:
        radial-gradient(ellipse at 12% 6%, rgba(150, 105, 40, 0.20), transparent 55%),
        radial-gradient(ellipse at 88% 94%, rgba(110, 65, 25, 0.18), transparent 60%),
        linear-gradient(180deg, #150f0a 0%, #0c0805 100%);
}

.block-container {
    max-width: 880px;
    padding-top: 2rem;
    padding-bottom: 6rem !important;   /* colchón inferior: la última opción nunca se corta */
}

h1, h2, h3, h4, h5, h6 {
    font-family: 'Cinzel', Georgia, serif !important;
    color: #d9b45e !important;
    letter-spacing: 0.05em;
}

/* ---------- Pergamino ---------- */
.pergamino {
    position: relative;
    background: linear-gradient(155deg, #251b10 0%, #1a1209 55%, #231808 100%);
    border: 1px solid #6d5228;
    border-radius: 6px;
    padding: 1.4rem 1.7rem 1.1rem 1.7rem;
    margin: 0.8rem 0;
    box-shadow:
        inset 0 0 90px rgba(0, 0, 0, 0.80),
        0 10px 30px rgba(0, 0, 0, 0.55);
    animation: aparecer 0.45s ease both;
}

@keyframes aparecer {
    from { opacity: 0; transform: translateY(6px); }
    to   { opacity: 1; transform: translateY(0); }
}

.pergamino p {
    font-family: 'EB Garamond', Georgia, serif;
    font-size: 1.08rem;
    line-height: 1.85;
    color: #e3d3b4;
    text-align: justify;
    margin: 0.55rem 0;
}

.maestro { color: #e9c878 !important; font-style: italic; }

.firma {
    text-align: right;
    color: #a8905e;            /* WCAG AA */
    font-size: 0.86rem;
    letter-spacing: 0.06em;
    margin-top: 0.9rem;
}

.adorno {
    display: block;
    text-align: center;
    color: #a8905e;
    font-size: 1rem;
    letter-spacing: 0.5em;
    margin-bottom: 0.55rem;
}

.acierto {
    border-color: #4d7a4d;
    box-shadow: inset 0 0 80px rgba(20, 60, 20, 0.30), 0 8px 26px rgba(0,0,0,0.5);
}
.fallo {
    border-color: #7a3a2a;
    box-shadow: inset 0 0 80px rgba(80, 20, 15, 0.32), 0 8px 26px rgba(0,0,0,0.5);
}

/* ---------- Honor (final épico) ---------- */
.honor {
    border-color: #e0b95f;
    box-shadow:
        inset 0 0 90px rgba(120, 90, 20, 0.35),
        0 0 34px rgba(224, 185, 95, 0.30);
}

/* ---------- Pregunta ---------- */
.pregunta-titulo {
    font-family: 'Cinzel', Georgia, serif;
    font-size: 0.95rem;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: #e0b95f;
    border-bottom: 1px solid #5a4220;
    padding-bottom: 0.45rem;
    margin-bottom: 0.9rem;
}

.pregunta-texto {
    font-family: 'EB Garamond', Georgia, serif;
    font-size: 1.16rem;
    line-height: 1.75;
    color: #eadcbf;
    margin-bottom: 0.2rem;
}

/* ---------- Botones ---------- */
div.stButton > button {
    font-family: 'Cinzel', Georgia, serif;
    background: linear-gradient(180deg, #3b2a14 0%, #241a0d 100%);
    border: 1px solid #8a6a33;
    color: #f0d59a;
    border-radius: 4px;
    padding: 0.7rem 1rem;
    letter-spacing: 0.05em;
    font-size: 1rem;
    transition: all 0.18s ease;
}
div.stButton > button:hover {
    background: linear-gradient(180deg, #5a421f 0%, #35240f 100%);
    border-color: #d9b45e;
    color: #fff3d0;
    box-shadow: 0 0 16px rgba(217, 180, 94, 0.35);
}
div.stButton > button:focus-visible {
    border-color: #d9b45e;
    color: #fff3d0;
    outline: 2px solid #e0b95f;
    outline-offset: 2px;
}

/* ---------- Barras de progreso ---------- */
div[data-testid="stProgress"] {
    background: #1b1209;
    border: 1px solid #4a3619;
    border-radius: 999px;
    height: 18px;
    padding: 2px;
}
div[data-testid="stProgress"] div[role="progressbar"] {
    background: linear-gradient(90deg, #6d4f1c 0%, #e0b95f 100%) !important;
    border-radius: 999px !important;
}

/* ---------- Etiquetas ---------- */
.atributo {
    font-family: 'Cinzel', Georgia, serif;
    color: #c9a860;
    letter-spacing: 0.12em;
    font-size: 0.9rem;
    text-transform: uppercase;
}
.cifra {
    font-family: 'Cinzel', Georgia, serif;
    color: #f0d59a;
    font-size: 0.95rem;
}

/* ---------- Imágenes enmarcadas ---------- */
div[data-testid="stImage"] img {
    border: 1px solid #6d5228 !important;
    border-radius: 5px !important;
    filter: brightness(0.82) sepia(0.18) contrast(1.05) saturate(0.9);
    box-shadow: 0 8px 28px rgba(0, 0, 0, 0.6);
    transition: filter 0.35s ease;
}
div[data-testid="stImage"] img:hover {
    filter: brightness(0.95) sepia(0.10) contrast(1.05) saturate(1);
}
div[data-testid="stImage"] { margin: 0 auto; }

.leyenda {
    text-align: center;
    font-family: 'Cinzel', Georgia, serif;
    color: #a8905e;
    font-size: 0.78rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    margin: 0.35rem 0 0.2rem 0;
}

/* ---------- Reproductor del soundtrack ---------- */
div[data-testid="stAudio"] {
    background: rgba(18, 13, 8, 0.70);
    border: 1px solid #4a3619;
    border-radius: 6px;
    padding: 0.35rem 0.5rem;
    margin: 0.2rem 0 0.6rem 0;
}
div[data-testid="stAudio"] audio { width: 100%; }

/* ---------- Puntos de preguntas restantes ---------- */
.puntos {
    display: block;
    text-align: center;
    color: #e0b95f;
    font-size: 0.95rem;
    letter-spacing: 0.4em;
    margin: -0.1rem 0 0.3rem 0;
}

.aviso-ultima {
    text-align: center;
    color: #e0b95f;
    letter-spacing: 0.3em;
    font-size: 0.8rem;
}

/* ---------- Actas del examen ---------- */
.actas { margin: 0.35rem 0 0 0; padding: 0; }
.actas p { margin: 0.18rem 0; text-align: left; font-size: 0.98rem; }

/* ---------- Barra de atributos FIJA (sticky) ----------
   El elemento pegado es el CONTENEDOR con clave `barra_atributos`
   (st.container(key=...) → [data-testid="stKey_barra_atributos"]).
   Es el único nodo que envuelve de verdad las etiquetas y las dos barras,
   así que no hace falta ningún <div> interior (se eliminó: sólo añadía ruido
   al DOM). `top` controla la separación respecto al borde superior. */
[data-testid="stKey_barra_atributos"] {
    position: -webkit-sticky;
    position: sticky;
    top: 0.35rem;
    z-index: 999;
    background: rgba(18, 13, 8, 0.88);
    backdrop-filter: blur(8px);
    -webkit-backdrop-filter: blur(8px);
    padding: 0.75rem 0.6rem 0.5rem 0.6rem;
    border-bottom: 1px solid #4a3619;
    border-radius: 0 0 8px 8px;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.45);
}

/* ---------- Limpieza de la interfaz de Streamlit ---------- */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
header { visibility: hidden; }
div[data-testid="stStatusWidget"] { display: none !important; }
[data-testid="stToolbar"] { display: none !important; }

/* ---------- Ajustes para móvil ---------- */
@media (max-width: 640px) {
    .block-container { padding-bottom: 5rem !important; }
    [data-testid="stKey_barra_atributos"] {
        top: 0;
        padding: 0.55rem 0.35rem 0.4rem 0.35rem;
    }
    .atributo { font-size: 0.78rem; letter-spacing: 0.06em; }
    .cifra { font-size: 0.85rem; }
    .pregunta-texto { font-size: 1.08rem; }
    div.stButton > button { font-size: 0.92rem; }
}

/* ---------- Movimiento reducido ---------- */
@media (prefers-reduced-motion: reduce) {
    * { animation: none !important; transition: none !important; }
}
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)

# ----------------------------------------------------------------------
#  COMPATIBILIDAD DE API
#  Estas variables son cachés de MÓDULO: viven entre reruns del mismo
#  proceso (no entre reinicios del servidor). Es lo deseable aquí —la API
#  de Streamlit no cambia a mitad de sesión— pero conviene tenerlo presente
#  si algún día se refactoriza a un helper o se prueba con runOnSave.
# ----------------------------------------------------------------------
_IMG_KW: dict | None = None
_BTN_KW: dict | None = None
_AUD_KW: dict | None = None
_STICKY_KEY: bool | None = None


def _parametros(func) -> set:
    try:
        return set(inspect.signature(func).parameters)
    except (TypeError, ValueError):
        return set()


def kwargs_imagen() -> dict:
    """`width='stretch'` en Streamlit moderno; `use_container_width` en versiones previas."""
    global _IMG_KW
    if _IMG_KW is None:
        p = _parametros(st.image)
        if "width" in p:
            _IMG_KW = {"width": "stretch"}
        elif "use_container_width" in p:
            _IMG_KW = {"use_container_width": True}
        else:
            _IMG_KW = {}
    return dict(_IMG_KW)


def kwargs_boton() -> tuple[dict, str]:
    """Ancho del botón + nombre del parámetro de estilo (`type` o `kind`)."""
    global _BTN_KW
    if _BTN_KW is None:
        p = _parametros(st.button)
        ancho = ({"width": "stretch"} if "width" in p
                 else {"use_container_width": True} if "use_container_width" in p
                 else {})
        _BTN_KW = (ancho, "type" if "type" in p else "kind")
    ancho, estilo = _BTN_KW
    return dict(ancho), estilo


def kwargs_audio() -> dict:
    """
    `autoplay` existe desde 1.10 y `loop` desde 1.28: se detectan por
    introspección para no reventar en versiones antiguas.
    """
    global _AUD_KW
    if _AUD_KW is None:
        p = _parametros(st.audio)
        kw = {"format": None}
        if "autoplay" in p and SONIDO_AUTOSTART:
            kw["autoplay"] = True
        if "loop" in p and SONIDO_BUCLE:
            kw["loop"] = True
        _AUD_KW = kw
    return dict(_AUD_KW)


def boton(label: str, *, key: str | None = None, on_click=None, args=None,
          primario: bool = False):
    ancho, estilo = kwargs_boton()
    kwargs = {
        "on_click": on_click,
        "args": args,
        estilo: "primary" if primario else "secondary",
    }
    if key is not None:
        kwargs["key"] = key
    return st.button(label, **ancho, **kwargs)


def _soporta_container_key() -> bool:
    """`st.container(key=...)` existe desde Streamlit 1.39 (permite CSS por clave)."""
    global _STICKY_KEY
    if _STICKY_KEY is None:
        _STICKY_KEY = "key" in _parametros(st.container)
    return _STICKY_KEY


# ----------------------------------------------------------------------
#  RECURSOS GRÁFICOS Y SONOROS
# ----------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def _b64_imagen(ruta: str) -> str:
    """Codificación base64 cacheada: sólo se lee el disco una vez por archivo."""
    with open(ruta, "rb") as f:
        return base64.b64encode(f.read()).decode()


@st.cache_data(show_spinner=False, ttl=60)
def _existe(ruta: str | None) -> bool:
    """
    Sonda de archivo con TTL de 60 s: barata en producción y, a la vez,
    permite añadir una imagen o una pista en caliente sin reiniciar.
    """
    try:
        return bool(ruta) and os.path.isfile(ruta)
    except (OSError, ValueError):
        return False


@st.cache_data(show_spinner=False, ttl=60)
def _cargar_audio(ruta: str) -> bytes:
    """
    Lee la pista con `with` (el descriptor se cierra siempre: nada de fugas
    de ficheros en cada rerun) y cachea los bytes para no releer el disco.
    """
    with open(ruta, "rb") as f:
        return f.read()


@st.cache_data(show_spinner=False, ttl=60)
def _ruta_audio() -> str | None:
    """
    Localiza el soundtrack. Busca por nombre en `sounds/` y, si no, toma
    cualquier audio que haya en esa carpeta. Las rutas se resuelven contra
    la carpeta del script (no contra el CWD), para que funcione igual en
    local y en Streamlit Cloud. Devuelve None si no hay nada: el juego
    sigue funcionando en silencio.
    """
    base = Path(__file__).resolve().parent
    raices = [base / CARPETA_SONIDO, Path(CARPETA_SONIDO), base]

    for raiz in raices:
        candidato = raiz / ARCHIVO_SONIDO
        if _existe(str(candidato)):
            return str(candidato)

    for raiz in raices[:2]:
        try:
            if not raiz.is_dir():
                continue
            for ext in FORMATOS_AUDIO:
                for pista in sorted(raiz.glob(f"*{ext}")):
                    if pista.is_file():
                        return str(pista)
        except OSError:
            continue
    return None


def _formato_audio(ruta: str) -> str:
    return FORMATOS_AUDIO.get(Path(ruta).suffix.lower(), "audio/mpeg")


def _ruta_utilizable(ruta: str | None) -> str | None:
    """Devuelve la imagen pedida o, si falta, el comodín (o None)."""
    if _existe(ruta):
        return ruta
    return IMAGEN_FUERA if _existe(IMAGEN_FUERA) else None


def imagen(ruta: str | None, *, leyenda: str | None = None, centrada: bool = False):
    """Dibuja una imagen enmarcada; silenciosa si no existe el archivo."""
    ruta_ok = _ruta_utilizable(ruta)
    if not ruta_ok:
        return

    def dibujar():
        st.image(ruta_ok, **kwargs_imagen())

    if centrada:
        _izq, cen, _der = st.columns([1, 2, 1])
        with cen:
            dibujar()
    else:
        dibujar()

    if leyenda:
        st.markdown(f"<div class='leyenda'>{leyenda}</div>", unsafe_allow_html=True)


def fondo_pantalla_inicio():
    """`salamanca.jpg` a pantalla completa con filtro oscuro para legibilidad."""
    if not _existe(IMAGEN_INICIO):
        return
    try:
        data = _b64_imagen(IMAGEN_INICIO)
    except Exception:
        return
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image:
                linear-gradient(rgba(10, 6, 3, 0.72), rgba(10, 6, 3, 0.88)),
                url("data:image/jpeg;base64,{data}") !important;
            background-size: cover !important;
            background-position: center !important;
            background-attachment: fixed !important;
            background-repeat: no-repeat !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def musica_de_fondo(slot=None):
    """
    Soundtrack en bucle, UNA sola vez por sesión.

    No se llama dentro de `render_examen()` a propósito: `st.audio` dentro de
    una pantalla se recrea en cada rerun (cada respuesta, cada "Continuar") y
    la música saltaría al segundo 0 una y otra vez. Aquí el reproductor vive
    en un `st.empty()` de posición FIJA (lo crea el enrutador antes de pintar
    la pantalla), y sólo se escribe en él la primera vez: en los reruns
    siguientes el hueco conserva su contenido y la pista sigue sonando sin
    cortes, de la cátedra al veredicto del maestro.

    Si `slot` es None (p. ej. desde otra pantalla), se usa `st` directamente.
    """
    destino = slot if slot is not None else st

    if st.session_state.get("sonido_iniciado"):
        return
    st.session_state["sonido_iniciado"] = True

    ruta = _ruta_audio()
    if not ruta:
        return
    try:
        datos = _cargar_audio(ruta)
    except Exception:
        return

    kw = kwargs_audio()
    kw["format"] = _formato_audio(ruta)
    destino.audio(datos, **kw)
    destino.markdown(
        "<div class='leyenda'>♪ &nbsp;Canto de las Escuelas</div>",
        unsafe_allow_html=True,
    )


# ----------------------------------------------------------------------
#  RESPUESTAS CANÓNICAS (una sola fuente de verdad por disputa)
#  Al reutilizar el MISMO objeto en `opciones` y `correcta_texto` queda
#  imposible que el barajado rompa el remapeo.
# ----------------------------------------------------------------------
R_TRINIDAD = ("El Hijo es «consubstancial» (homoousios) al Padre: engendrado, no creado, "
              "verdadero Dios de verdadero Dios.")
R_EUCARISTIA = ("Por la transubstanciación, todo el pan se convierte en el Cuerpo de Cristo; "
                "permanecen solo los accidentes.")
R_MAGISTERIO = ("La Tradición apostólica y el Magisterio, junto a la Escritura, "
                "transmiten fielmente la Revelación.")
R_CALCEDONIA = ("Cristo es verdadero Dios y verdadero hombre, en dos naturalezas "
                "sin confusión, sin cambio, sin división y sin separación, en una sola Persona.")
R_THEOTOKOS = ("María es Madre de Dios (Theotókos), porque quien nació de ella "
               "es una sola Persona: el Verbo encarnado.")
R_FERAZON = ("La fe y la razón son dos fuentes del mismo Dios: se purifican "
             "y se sostienen mutuamente, como enseñó Tomás de Aquino.")

# ----------------------------------------------------------------------
#  BANCO DE PREGUNTAS · pool de 6, se juegan PREGUNTAS_POR_PARTIDA
# ----------------------------------------------------------------------
PREGUNTAS = [
    {
        "id": "trinidad",
        "categoria": "I · La Santísima Trinidad",
        "imagen": "hereje.jpg",
        "leyenda": "Fig. I · El hereje ante las Escuelas",
        "pregunta": (
            "Un hereje arriano discute contigo en el patio de las Escuelas Mayores y sostiene: "
            "«Jesús es una criatura excelsa, la primera de todas, pero no es Dios». "
            "¿Cuál es tu respuesta conforme a la fe de Nicea?"
        ),
        "opciones": [
            "El Hijo es una criatura excelsa, superior a los ángeles, pero no Dios.",
            R_TRINIDAD,
            "El Padre y el Hijo son dos dioses unidos por la caridad.",
            "El Hijo es una emanación del Espíritu Santo, subordinada al Padre.",
        ],
        "correcta_texto": R_TRINIDAD,
        "exito": "¡Bien, Fray Julián! Has defendido la consustancialidad del Hijo.",
        "explicacion": (
            "En el Concilio de Nicea (325) la Iglesia confesó que el Hijo es <em>homoousios</em> "
            "—de una misma sustancia— que el Padre, «engendrado, no creado». Negar la divinidad de Cristo "
            "(arrianismo) equivale a negar que Dios mismo nos haya salvado: solo Dios puede redimir."
        ),
    },
    {
        "id": "eucaristia",
        "categoria": "II · La Sagrada Eucaristía",
        "imagen": "eucaristia.jpg",
        "leyenda": "Fig. II · El altar y el misterio",
        "pregunta": (
            "Un adversario te interrumpe: «En la Cena el pan no es más que un símbolo, "
            "un memorial que nos recuerda la muerte del Señor». ¿Qué respondes?"
        ),
        "opciones": [
            "El pan es solo un signo que nos recuerda la Última Cena.",
            "Cristo está presente únicamente en la asamblea reunida en su nombre.",
            R_EUCARISTIA,
            "El pan se destruye y queda una apariencia vacía sin realidad alguna.",
        ],
        "correcta_texto": R_EUCARISTIA,
        "exito": "¡Exacto! Has distinguido con precisión la sustancia de los accidentes.",
        "explicacion": (
            "La transubstanciación —definida en el Lateranense IV (1215) y confirmada en Trento— "
            "significa que toda la sustancia del pan se convierte en la sustancia del Cuerpo de Cristo, "
            "permaneciendo únicamente los accidentes sensibles. «Esto es mi Cuerpo» (Lc 22,19) "
            "no es metáfora ni simple memorial."
        ),
    },
    {
        "id": "magisterio",
        "categoria": "III · La Autoridad de la Iglesia",
        "imagen": "maestro.jpg",
        "leyenda": "Fig. III · El Maestro de las Escuelas",
        "pregunta": (
            "El maestro de los herejes te desafía ante el tribunal: «Basta la sola Escritura; "
            "no necesitamos Tradición ni Magisterio. ¡La Iglesia es una invención humana!». "
            "¿Cómo respondes?"
        ),
        "opciones": [
            "Cada fiel debe interpretar la Escritura según su propio juicio, sin someterse a nadie.",
            "La Iglesia es una institución humana que estorba la libertad del Evangelio.",
            "La Escritura y la Tradición no guardan relación alguna entre sí.",
            R_MAGISTERIO,
        ],
        "correcta_texto": R_MAGISTERIO,
        "exito": "¡Magistral! Has defendido la Tradición apostólica y el Magisterio.",
        "explicacion": (
            "La Revelación nos llega por la Escritura y la Tradición, custodiadas por el Magisterio "
            "de la Iglesia —así lo enseñó el Concilio de Trento—. La Iglesia no es una invención humana: "
            "fue fundada por Cristo sobre Pedro (Mt 16,18) y es «columna y fundamento de la verdad» "
            "(1 Tim 3,15)."
        ),
    },
    {
        "id": "calcedonia",
        "categoria": "IV · Las Dos Naturalezas de Cristo",
        "imagen": "calcedonia.jpg",
        "leyenda": "Fig. IV · El Pantocrátor de Calcedonia",
        "pregunta": (
            "Un monje monofisita te replica: «En Cristo solo hay una naturaleza, la divina; "
            "la humanidad quedó absorbida como una gota en el mar». "
            "¿Qué confiesa la fe de Calcedonia?"
        ),
        "opciones": [
            "Cristo tiene una sola naturaleza: la divina, que absorbió la humana.",
            R_CALCEDONIA,
            "Cristo es un hombre adoptado por Dios en el bautismo del Jordán.",
            "Cristo es una teofanía: Dios tomó apariencia humana, pero no carne real.",
        ],
        "correcta_texto": R_CALCEDONIA,
        "exito": "¡Justo! Has confesado las dos naturalezas en una sola Persona.",
        "explicacion": (
            "El Concilio de Calcedonia (451) definió que Cristo es <em>verdadero Dios y verdadero hombre</em>, "
            "conocido en dos naturalezas <em>sin confusión, sin cambio, sin división y sin separación</em>, "
            "consubstancial al Padre en la divinidad y a nosotros en la humanidad, en una sola Persona "
            "(<em>hypóstasis</em>). El monofisismo niega su humanidad real; el nestorianismo, "
            "la unidad de la Persona."
        ),
    },
    {
        "id": "mariologia",
        "categoria": "V · La Theotókos",
        "imagen": "theotokos.jpg",
        "leyenda": "Fig. V · La Theotókos de Éfeso",
        "pregunta": (
            "Un predicador anuncia: «María no puede llamarse Madre de Dios; "
            "fue solo madre del hombre Jesús». ¿Cómo responde la fe de Éfeso?"
        ),
        "opciones": [
            "María es madre solo del hombre Jesús, no de la Persona divina.",
            R_THEOTOKOS,
            "María es una criatura más; su maternidad es puramente simbólica.",
            "María es madre del Espíritu Santo, que se encarnó en ella.",
        ],
        "correcta_texto": R_THEOTOKOS,
        "exito": "¡Excelente! Has defendido el título de Theotókos frente a Nestorio.",
        "explicacion": (
            "El Concilio de Éfeso (431) proclamó a María <em>Theotókos</em>, Madre de Dios. "
            "No porque haya engendrado a la divinidad —lo divino no tiene madre—, sino porque "
            "el que nació de ella es una sola Persona: el Hijo de Dios hecho carne. "
            "Nestorio dividía a Cristo en un hombre y un Verbo; la Iglesia confesó la unidad de la Persona."
        ),
    },
    {
        "id": "fe_razon",
        "categoria": "VI · Fe y Razón",
        "imagen": "aristoteles.jpg",
        "leyenda": "Fig. VI · El claustro de las Escuelas",
        "pregunta": (
            "Un bachiller te provoca en el claustro: «La razón contradice a la fe; "
            "el filósofo Aristóteles y el Evangelio no pueden ir juntos». "
            "¿Qué responde la escuela salmantina?"
        ),
        "opciones": [
            "La razón contradice siempre a la fe; hay que elegir una de las dos.",
            R_FERAZON,
            "La filosofía es obra del demonio; solo la Escritura es verdadera.",
            "La razón puede demostrar por sí sola todos los misterios de la fe.",
        ],
        "correcta_texto": R_FERAZON,
        "exito": "¡Bien dicho! Has defendido la armonía entre fe y razón.",
        "explicacion": (
            "Santo Tomás de Aquino (1225–1274), cuya autoridad presidía las aulas salmantinas, enseñó que "
            "<em>la gracia no destruye la naturaleza, sino que la perfecciona</em>. Fe y razón proceden "
            "del mismo Dios y no pueden contradecirse: la razón alcanza los preámbulos de la fe "
            "y depura la inteligencia; la fe ilumina lo que la razón no abarca."
        ),
    },
]

# ----------------------------------------------------------------------
#  ESTADO DEL JUEGO
# ----------------------------------------------------------------------
DEFAULTS = {
    "pantalla": "inicio",
    "sabiduria": 0,
    "fe": 100,
    "preguntas_restantes": PREGUNTAS_POR_PARTIDA,
    "indice": 0,
    "resultado": None,
    "aciertos": 0,
    "fallos": 0,
    "partida_preguntas": None,
    "historial": None,
    "toast": None,
    "toast_icon": None,
}

for _clave, _valor in DEFAULTS.items():
    if _clave not in st.session_state:
        st.session_state[_clave] = _valor

if st.session_state["historial"] is None:
    st.session_state["historial"] = []

# Fuera de DEFAULTS a propósito: `reiniciar_partida()` NO toca esta clave,
# así la música no se reinicia al volver a empezar.
if "sonido_iniciado" not in st.session_state:
    st.session_state["sonido_iniciado"] = False


def _construir_partida() -> list[dict]:
    """
    Elige al azar PREGUNTAS_POR_PARTIDA disputas del pool y baraja sus opciones.
    Cada pregunta devuelta lleva:
      · 'opciones' barajadas
      · 'correcta' remapeada a índice (int) dentro de las opciones barajadas
    """
    total = min(PREGUNTAS_POR_PARTIDA, len(PREGUNTAS))
    partida = []
    for preg in random.sample(PREGUNTAS, total):
        opciones = list(preg["opciones"])
        correcta_texto = preg["correcta_texto"]
        random.shuffle(opciones)
        # Salvaguarda: si el texto canónico no estuviera en la lista, no rompemos la partida.
        correcta_idx = next(
            (i for i, o in enumerate(opciones) if o == correcta_texto), 0
        )
        partida.append({**preg, "opciones": opciones, "correcta": correcta_idx})
    return partida


if st.session_state["partida_preguntas"] is None:
    st.session_state["partida_preguntas"] = _construir_partida()


# ----------------------------------------------------------------------
#  FUNCIONES DE ESTADO
# ----------------------------------------------------------------------
def reiniciar_partida():
    for k, v in DEFAULTS.items():
        st.session_state[k] = v
    st.session_state["historial"] = []
    st.session_state["partida_preguntas"] = _construir_partida()


def iniciar_examen():
    st.session_state["pantalla"] = "examen"


def siguiente_pregunta():
    st.session_state["indice"] += 1
    st.session_state["resultado"] = None
    if (st.session_state["indice"] >= len(st.session_state["partida_preguntas"])
            or st.session_state["fe"] <= 0):
        st.session_state["pantalla"] = "final"


def responder(indice_opcion: int):
    preg = st.session_state["partida_preguntas"][st.session_state["indice"]]
    correcta = preg["correcta"]

    elegido = f"{'ABCD'[indice_opcion]}) {preg['opciones'][indice_opcion]}"
    correcta_txt = f"{'ABCD'[correcta]}) {preg['opciones'][correcta]}"

    if indice_opcion == correcta:
        st.session_state["sabiduria"] = min(100, st.session_state["sabiduria"] + 30)
        st.session_state["fe"] = min(100, st.session_state["fe"] + 5)   # respiro narrativo
        st.session_state["aciertos"] += 1
        st.session_state["resultado"] = {
            "tipo": "acierto",
            "texto": preg["exito"],
            "explicacion": preg["explicacion"],
        }
        st.session_state["toast"] = "✦ La Verdad te sostiene"
        st.session_state["toast_icon"] = "📜"
        st.session_state["historial"].append(
            {"categoria": preg["categoria"], "acierto": True}
        )
    else:
        # -35 calibrado: fallar las TRES preguntas agota la Fe (100 → 65 → 30 → 0).
        st.session_state["fe"] = max(0, st.session_state["fe"] - 35)
        st.session_state["fallos"] += 1
        st.session_state["resultado"] = {
            "tipo": "fallo",
            "elegido": elegido,
            "correcta": correcta_txt,
            "explicacion": preg["explicacion"],
        }
        st.session_state["toast"] = "⚠ La duda te corroe"
        st.session_state["toast_icon"] = "🕯"
        st.session_state["historial"].append(
            {"categoria": preg["categoria"], "acierto": False}
        )

    st.session_state["preguntas_restantes"] = max(
        0, st.session_state["preguntas_restantes"] - 1
    )
    # No saltamos al final aquí: dejamos leer la explicación y el jugador
    # pulsa "Continuar" (siguiente_pregunta decide el desenlace).


# ----------------------------------------------------------------------
#  COMPONENTES
# ----------------------------------------------------------------------
def consumir_toast():
    """
    Muestra el micro-feedback pendiente y lo limpia.
    Se llama UNA vez por rerun desde el enrutador (antes de pintar la pantalla),
    de modo que el aviso aparece justo al responder —nunca al navegar— y no se
    pierde si la jugada termina la partida y la pantalla siguiente es el final.
    """
    if st.session_state.get("toast"):
        st.toast(st.session_state["toast"],
                 icon=st.session_state.get("toast_icon") or "📜")
        st.session_state["toast"] = None
        st.session_state["toast_icon"] = None


def barra_atributos():
    """
    Barra fija superior (sticky) con Sabiduría y Fe.

    Lo que se pega es el contenedor con clave `barra_atributos`, no un <div>
    interno: las columnas de Streamlit se renderizan como hermanos del markdown,
    así que un div suelto nunca las envolvía. Sin div interior el DOM queda
    limpio y el `top` lo controla la regla [data-testid="stKey_barra_atributos"].
    En Streamlit < 1.39 (sin `key=` en st.container) la barra simplemente no se
    fija: el juego sigue funcionando igual.
    """
    contenedor = (
        st.container(key="barra_atributos")
        if _soporta_container_key()
        else st.container()
    )

    with contenedor:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("<span class='atributo'>📜 Sabiduría</span>",
                        unsafe_allow_html=True)
            st.progress(min(max(st.session_state["sabiduria"], 0), 100) / 100)
            st.markdown(
                f"<div class='cifra'>{st.session_state['sabiduria']} / 100</div>",
                unsafe_allow_html=True,
            )
        with c2:
            st.markdown("<span class='atributo'>✝ Fe</span>", unsafe_allow_html=True)
            st.progress(min(max(st.session_state["fe"], 0), 100) / 100)
            st.markdown(
                f"<div class='cifra'>{st.session_state['fe']} / 100</div>",
                unsafe_allow_html=True,
            )


def puntos_restantes():
    n = st.session_state["preguntas_restantes"]
    total = len(st.session_state["partida_preguntas"])
    marcado = "●" * n + "○" * max(0, total - n)
    st.markdown(
        f"<span class='puntos' role='img' aria-label='Quedan {n} preguntas de {total}'>"
        f"{marcado}</span>",
        unsafe_allow_html=True,
    )


def render_inicio():
    fondo_pantalla_inicio()

    st.markdown(
        "<div style='text-align:center; font-family:Cinzel,serif; font-size:0.78rem; "
        "letter-spacing:0.35em; color:#a8905e; margin-bottom:0.2rem;'>"
        "SALAMANTICA · A.D. MCCCCLXXXXIX</div>",
        unsafe_allow_html=True,
    )
    st.title("El Debate de Salamanca")
    st.markdown(
        "<div style='text-align:center; color:#a08a63; letter-spacing:0.22em; "
        "font-size:0.82rem; margin-top:-0.6rem; margin-bottom:1.2rem;'>"
        "UN RPG DE TEXTO TEOLÓGICO</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="pergamino" role="region" aria-label="Palabras del maestro">
            <span class="adorno" aria-hidden="true">❦</span>
            <p class="maestro">«Date prisa, hermano, el tiempo corre. Los herejes se multiplican
            y necesitamos hombres con conocimiento teológico.</p>
            <p class="maestro">Si quieres ir a la misión, primero debes demostrar que dominas
            la apologética.»</p>
            <p class="firma">— El Maestro de las Escuelas · Universidad de Salamanca</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    total_pool = len(PREGUNTAS)
    st.markdown(
        f"""
        <div class="pergamino" role="region" aria-label="Presentación de Fray Julián">
            <p><strong>Fray Julián de Toledo</strong>, 24 años, arrodillado ante su maestro
            en el patio de las Escuelas Mayores. El aire huele a incienso y a pergamino viejo.
            El tribunal extraerá <strong>{PREGUNTAS_POR_PARTIDA} disputas de entre {total_pool}</strong>,
            al azar, y en orden y forma distintos en cada partida.</p>
            <p style="color:#a8905e; font-style:italic;">Cátedras del pool: la Trinidad · la Eucaristía ·
            la Autoridad de la Iglesia · las dos naturalezas de Cristo · la Theotókos · fe y razón.</p>
            <p style="color:#a8905e; font-style:italic;">Sabiduría 0 &nbsp;·&nbsp; Fe 100
            &nbsp;·&nbsp; Preguntas restantes {PREGUNTAS_POR_PARTIDA}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")
    boton("⚔  Aceptar el desafío", on_click=iniciar_examen, primario=True)


def render_resultado():
    r = st.session_state["resultado"]

    if r["tipo"] == "acierto":
        st.markdown(
            f"""
            <div class="pergamino acierto" role="status" aria-live="polite">
                <div class="pregunta-titulo" style="color:#9fe0a0; border-bottom-color:#3f6b3f;">
                    ✦ ACIERTO
                </div>
                <p style="color:#f0d59a;">{r['texto']}</p>
                <p style="font-size:0.98rem; color:#cdbb96;">{r['explicacion']}</p>
                <p class="firma">+30 de Sabiduría · +5 de Fe</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"""
            <div class="pergamino fallo" role="status" aria-live="polite">
                <div class="pregunta-titulo" style="color:#e88a7a; border-bottom-color:#6b2f2f;">
                    ✖ HAS FALLADO
                </div>
                <p style="color:#e3d3b4;">Elegiste: <em>{r['elegido']}</em></p>
                <p style="color:#d9b45e; margin-top:0.6rem;">
                    <strong>Respuesta correcta:</strong> {r['correcta']}</p>
                <p style="font-size:0.98rem; color:#cdbb96;">{r['explicacion']}</p>
                <p class="firma">−35 de Fe</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_examen():
    indice = st.session_state["indice"]
    partida = st.session_state["partida_preguntas"]

    if indice >= len(partida):
        st.session_state["pantalla"] = "final"
        st.rerun()

    st.markdown(
        "<div style='text-align:center; font-family:Cinzel,serif; font-size:1.3rem; "
        "color:#d9b45e; letter-spacing:0.12em;'>EL EXAMEN DE APOLOGÉTICA</div>"
        "<div style='text-align:center; color:#a8905e; letter-spacing:0.22em; "
        "font-size:0.78rem; margin-top:0.3rem;'>FRAY JULIÁN · TRIBUNAL DE SALAMANCA</div>",
        unsafe_allow_html=True,
    )

    st.write("")
    barra_atributos()

    # El soundtrack NO va aquí: lo gestiona el enrutador con `musica_de_fondo()`
    # (ver la nota en su docstring). Ponerlo en esta función reiniciaría la
    # pista en cada respuesta y en cada "Continuar".

    st.markdown(
        f"<p style='text-align:center; letter-spacing:0.25em; color:#a08a63; "
        f"font-size:0.82rem; margin-top:0.4rem;'>DISPUTA {indice + 1} DE {len(partida)}"
        f" &nbsp;·&nbsp; RESTANTES: {st.session_state['preguntas_restantes']}</p>",
        unsafe_allow_html=True,
    )
    puntos_restantes()

    preg = partida[indice]

    if st.session_state["resultado"] is None:
        if st.session_state["preguntas_restantes"] == 1:
            st.markdown(
                "<p class='aviso-ultima'>⚜ &nbsp;ÚLTIMA DISPUTA&nbsp; ⚜</p>",
                unsafe_allow_html=True,
            )
        imagen(preg.get("imagen"), leyenda=preg.get("leyenda"))
        st.write("")

        st.markdown(
            f"<div class='pergamino' role='region' aria-label='Enunciado de la disputa'>"
            f"<span class='adorno' aria-hidden='true'>❦</span>"
            f"<div class='pregunta-titulo'>{preg['categoria']}</div>"
            f"<div class='pregunta-texto'>{preg['pregunta']}</div>"
            f"</div>",
            unsafe_allow_html=True,
        )
        st.write("")
        for i, opcion in enumerate(preg["opciones"]):
            boton(
                f"{'ABCD'[i]})  {opcion}",
                key=f"opcion_{indice}_{i}",
                on_click=responder,
                args=(i,),
            )
    else:
        render_resultado()
        st.write("")
        if (st.session_state["fe"] <= 0
                or st.session_state["preguntas_restantes"] == 0):
            boton("✦  Recibir el juicio del maestro",
                  on_click=siguiente_pregunta, primario=True)
        else:
            boton("➜ Continuar", on_click=siguiente_pregunta, primario=True)


def actas_del_examen():
    filas = "".join(
        f"<p style='color:{'#9fe0a0' if it['acierto'] else '#e88a7a'};'>"
        f"{'✔' if it['acierto'] else '✘'} &nbsp;{it['categoria']}</p>"
        for it in st.session_state["historial"]
    )
    if not filas:
        return
    st.markdown(
        f"<div class='pergamino' role='region' aria-label='Actas del examen'>"
        f"<span class='adorno' aria-hidden='true'>❦</span>"
        f"<div class='pregunta-titulo' style='text-align:center;'>Actas del examen</div>"
        f"<div class='actas' role='list'>{filas}</div>"
        f"</div>",
        unsafe_allow_html=True,
    )


def render_final():
    fe = st.session_state["fe"]
    sab = st.session_state["sabiduria"]
    aciertos = st.session_state["aciertos"]
    total = len(st.session_state["partida_preguntas"])

    st.markdown(
        "<div style='text-align:center; font-family:Cinzel,serif; font-size:1.35rem; "
        "color:#d9b45e; letter-spacing:0.18em;'>EL JUICIO DEL MAESTRO</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<div style='text-align:center; color:#a8905e; letter-spacing:0.2em; "
        "font-size:0.8rem; margin-bottom:1.2rem;'>"
        f"Sabiduría {sab} · Fe {fe} · Aciertos {aciertos}/{total} · "
        f"Fallos {st.session_state['fallos']}/{total} · "
        f"Sin examinar {st.session_state['preguntas_restantes']}</div>",
        unsafe_allow_html=True,
    )

    barra_atributos()
    st.write("")

    imagen(IMAGEN_FINAL, leyenda="El Maestro dicta sentencia", centrada=True)
    st.write("")

    # ---- Cuatro desenlaces ----
    if fe <= 0:
        titulo = "HAS PERDIDO LA FE"
        mensaje = "Has dudado demasiado. Regresa al convento a estudiar las Escrituras."
        clase = "fallo"
        adorno = "✝"
    elif aciertos == total:
        titulo = "APROBADO CON HONORES"
        mensaje = ("El maestro se pone en pie, con los ojos húmedos: «¡Magistral, Fray Julián! "
                   "En mis largos años de cátedra jamás vi tal dominio de la doctrina sagrada. "
                   "Toma mi bendición y mi báculo: parte sin temor, pues la Verdad camina contigo».")
        clase = "acierto honor"
        adorno = "✠ &nbsp; ✦ &nbsp; ✠"
    elif sab > 50:
        titulo = "APROBADO"
        mensaje = ("El maestro asiente. Has sido aprobado. "
                   "Prepárate para partir hacia los reinos herejes.")
        clase = "acierto"
        adorno = "❦"
    else:
        titulo = "NO APROBADO"
        mensaje = ("El maestro cierra el libro con un suspiro: «No basta con la buena voluntad, "
                   "hermano. Vuelve a las Escrituras y regresa cuando tu sabiduría supere tu temor». "
                   "No has sido aprobado.")
        clase = ""
        adorno = "❦"

    st.markdown(
        f"""
        <div class="pergamino {clase}" role="region" aria-label="Veredicto del maestro">
            <span class="adorno" aria-hidden="true">{adorno}</span>
            <div class="pregunta-titulo" style="text-align:center; border-bottom:1px solid #5a4220;">
                {titulo}
            </div>
            <p style="font-size:1.2rem; line-height:1.8; text-align:center; color:#f0d59a;">
                {mensaje}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    actas_del_examen()

    st.write("")
    boton("↻ Volver a empezar", on_click=reiniciar_partida, primario=True)


# ----------------------------------------------------------------------
#  ENRUTADOR PRINCIPAL
# ----------------------------------------------------------------------
consumir_toast()      # micro-feedback: una vez por rerun, justo tras responder

# Hueco FIJO para el soundtrack: se crea en la misma posición en cada rerun y
# sólo se rellena la primera vez, así la música suena sin cortes en todas las
# pantallas (inicio → examen → juicio) y no se reinicia al responder.
slot_audio = st.empty()
musica_de_fondo(slot_audio)

if st.session_state["pantalla"] == "inicio":
    render_inicio()
elif st.session_state["pantalla"] == "examen":
    render_examen()
else:
    render_final()
