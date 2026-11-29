Aquí tienes el código completo, corregido con tu URL real de audio (raw) y listo para copiar y pegar. Solo tienes que borrar todo lo que hay en tu app.py actual de GitHub y pegar este bloque.

```python
import base64
import inspect
import json
import os
import random

import streamlit as st

# ======================================================================
#  EL DEBATE DE SALAMANCA  ·  RPG de texto teológico
#  v8 · pool de 10 disputas · 3 al azar · opciones barajadas
#       racha de aciertos · música persistente · preguntas extra por JSON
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
ANIO = 1499                        # año de la ambientación (se muestra en romano)
PREGUNTAS_POR_PARTIDA = 3

SAB_ACIERTO = 30                   # sabiduría por acierto
BONO_RACHA = 10                    # sabiduría extra desde el 2.º acierto seguido
FE_ACIERTO = 5
FE_FALLO = 35

IMAGEN_INICIO = "salamanca.jpg"    # fondo a pantalla completa
IMAGEN_FINAL = "maestro.jpg"       # veredicto del maestro
IMAGEN_FUERA = "maestro.jpg"       # comodín si falta la imagen de una disputa

ARCHIVO_EXTRA = "preguntas_extra.json"   # opcional: más disputas sin tocar el código

# ----------------------------------------------------------------------
#  CONFIGURACIÓN DE SONIDO
# ----------------------------------------------------------------------
URL_SOUNDTRACK_RAW = (
    "https://github.com/melchorperezdeholguin/salamanca/raw/main/soundtrack.mp3"
)
MODO_AUDIO = "html" # "html" o "streamlit"
SONIDO_BUCLE = True

# ----------------------------------------------------------------------
#  UTILIDADES
# ----------------------------------------------------------------------
def a_romano(n: int) -> str:
    tabla = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"),
             (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"),
             (5, "V"), (4, "IV"), (1, "I")]
    salida = ""
    for valor, letras in tabla:
        while n >= valor:
            salida += letras
            n -= valor
    return salida

ANIO_ROMANO = a_romano(ANIO)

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
    padding-bottom: 6rem !important;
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
    color: #a8905e;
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

/* ---------- Racha ---------- */
.racha {
    text-align: center;
    color: #f0d59a;
    font-family: 'Cinzel', Georgia, serif;
    letter-spacing: 0.22em;
    font-size: 0.8rem;
    margin: 0.1rem 0 0.4rem 0;
}

/* ---------- Actas del examen ---------- */
.actas { margin: 0.35rem 0 0 0; padding: 0; }
.actas p { margin: 0.18rem 0; text-align: left; font-size: 0.98rem; }

/* ---------- Barra de atributos FIJA (sticky) ---------- */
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
# ----------------------------------------------------------------------
_IMG_KW: dict | None = None
_BTN_KW: dict | None = None
_STICKY_KEY: bool | None = None


def _parametros(func) -> set:
    try:
        return set(inspect.signature(func).parameters)
    except (TypeError, ValueError):
        return set()


def kwargs_imagen() -> dict:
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
    global _BTN_KW
    if _BTN_KW is None:
        p = _parametros(st.button)
        ancho = ({"width": "stretch"} if "width" in p
                 else {"use_container_width": True} if "use_container_width" in p
                 else {})
        _BTN_KW = (ancho, "type" if "type" in p else "kind")
    ancho, estilo = _BTN_KW
    return dict(ancho), estilo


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
    global _STICKY_KEY
    if _STICKY_KEY is None:
        _STICKY_KEY = "key" in _parametros(st.container)
    return _STICKY_KEY


# ----------------------------------------------------------------------
#  RECURSOS GRÁFICOS
# ----------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def _b64_imagen(ruta: str) -> str:
    with open(ruta, "rb") as f:
        return base64.b64encode(f.read()).decode()


@st.cache_data(show_spinner=False, ttl=60)
def _existe(ruta: str | None) -> bool:
    try:
        return bool(ruta) and os.path.isfile(ruta)
    except (OSError, ValueError):
        return False


def _ruta_utilizable(ruta: str | None) -> str | None:
    if _existe(ruta):
        return ruta
    return IMAGEN_FUERA if _existe(IMAGEN_FUERA) else None


def imagen(ruta: str | None, *, leyenda: str | None = None, centrada: bool = False):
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


# ----------------------------------------------------------------------
#  SONIDO · se dibuja en CADA ejecución (idéntico → el navegador lo conserva)
# ----------------------------------------------------------------------
def musica_de_fondo(slot):
    """
    Streamlit borra de la pantalla lo que el script no vuelve a dibujar.
    Por eso el reproductor se emite en cada ejecución, siempre con el mismo
    HTML: así el navegador mantiene el elemento y la música no se corta.
    """
    if MODO_AUDIO == "streamlit":
        with slot.container():
            st.audio(URL_SOUNDTRACK_RAW, format="audio/mpeg", loop=SONIDO_BUCLE)
        return

    bucle = "loop" if SONIDO_BUCLE else ""
    slot.markdown(
        f"""
        <div style="margin-top: 10px; padding: 10px;
                    background: rgba(0,0,0,0.35); border-radius: 8px;
                    text-align: center; border: 1px solid #4a3619;">
            <p style="color: #d9b45e; font-family: Cinzel, serif;
                      font-size: 0.8rem; margin-bottom: 6px;
                      letter-spacing: 0.2em;">♪ Canto de las Escuelas</p>
            <audio controls {bucle} preload="auto"
                   style="width: 100%; max-width: 420px; height: 40px;">
                <source src="{URL_SOUNDTRACK_RAW}" type="audio/mpeg">
                Tu navegador no soporta audio HTML5.
            </audio>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ----------------------------------------------------------------------
#  RESPUESTAS CANÓNICAS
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
R_GRACIA = ("Tras el pecado de Adán, el hombre necesita la gracia de Dios para todo bien "
            "que conduce a la salvación: esta es don, no mérito de sus solas fuerzas.")
R_FILIOQUE = ("El Espíritu Santo procede eternamente del Padre y del Hijo, "
              "como de un solo principio.")
R_PURGATORIO = ("Quienes mueren en gracia pero no del todo purificados se purifican tras la "
                "muerte, y las oraciones y limosnas de los vivos los ayudan.")
R_PRESENCIA = ("Cristo está presente entero —Cuerpo, Sangre, Alma y Divinidad— bajo cada "
               "especie y bajo cada una de sus partes: al partir la hostia no se divide Cristo.")

# ----------------------------------------------------------------------
#  BANCO DE PREGUNTAS · pool base de 10 (+ las de ARCHIVO_EXTRA)
# ----------------------------------------------------------------------
PREGUNTAS_BASE = [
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
            "La transubstanciación —definida en el Concilio Lateranense IV (1215) y explicada por "
            "Santo Tomás— significa que toda la sustancia del pan se convierte en la sustancia del "
            "Cuerpo de Cristo, permaneciendo únicamente los accidentes sensibles. «Esto es mi Cuerpo» "
            "(Lc 22,19) no es metáfora ni simple memorial."
        ),
    },
    {
        "id": "magisterio",
        "categoria": "III · La Autoridad de la Iglesia",
        "imagen": "magisterio.jpg",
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
            "de la Iglesia, como lo enseñaron los Padres y los concilios. El propio Apóstol pide "
            "mantener las tradiciones recibidas (2 Tes 2,15). La Iglesia no es una invención humana: "
            "fue fundada por Cristo sobre Pedro (Mt 16,18) y es columna de la verdad (1 Tim 3,15)."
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
    {
        "id": "pelagianismo",
        "categoria": "VII · La Gracia y el Pecado Original",
        "imagen": "pelagio.jpg",
        "leyenda": "Fig. VII · La disputa sobre la gracia",
        "pregunta": (
            "Un discípulo de Pelagio sostiene en el claustro: «El hombre nace sin herida alguna "
            "y puede salvarse por sus solas fuerzas; la gracia es un simple auxilio opcional». "
            "¿Qué enseña la Iglesia, con Agustín de Hipona?"
        ),
        "opciones": [
            "El hombre se salva por sus propias fuerzas; la gracia solo le facilita el camino.",
            "El pecado de Adán no dañó a sus descendientes: cada alma nace como Adán antes de pecar.",
            "El hombre está predestinado de antemano y su libre voluntad no cuenta para nada.",
            R_GRACIA,
        ],
        "correcta_texto": R_GRACIA,
        "exito": "¡Bien, Fray Julián! Has defendido la necesidad de la gracia.",
        "explicacion": (
            "Pelagio (siglo V) negaba el pecado original y afirmaba que la voluntad bastaba para salvarse. "
            "Agustín de Hipona lo refutó, y su doctrina fue condenada en Cartago (418) y en Éfeso (431); "
            "el Concilio de Orange (529) afirmó después la primacía de la gracia. "
            "Cristo mismo advierte que sin Él nada podemos hacer (Jn 15,5): la salvación es don de Dios, "
            "que sana y eleva nuestra libertad sin anularla."
        ),
    },
    {
        "id": "filioque",
        "categoria": "VIII · El Espíritu Santo y el Filioque",
        "imagen": "filioque.jpg",
        "leyenda": "Fig. VIII · El monje griego en el exilio",
        "pregunta": (
            "Un monje griego exiliado, llegado de Oriente, objeta: «El Espíritu Santo procede solo "
            "del Padre; vuestro <em>Filioque</em> es una añadidura ilegítima al Credo». "
            "¿Qué sostiene la fe de la Iglesia latina?"
        ),
        "opciones": [
            "El Espíritu Santo procede solo del Padre; el Hijo no tiene parte en su procesión.",
            "El Espíritu Santo procede únicamente del Hijo, no del Padre.",
            R_FILIOQUE,
            "El Espíritu Santo es una criatura enviada por el Padre y por el Hijo.",
        ],
        "correcta_texto": R_FILIOQUE,
        "exito": "¡Justo! Toledo, tu ciudad, ya lo confesó en el año 589.",
        "explicacion": (
            "La Iglesia latina confiesa que el Espíritu procede del Padre y del Hijo como de un solo "
            "principio. La fórmula <em>Filioque</em> se profesó en el III Concilio de Toledo (589) y fue "
            "definida en Lyon II (1274) y en Florencia (1439). El Padre es el origen sin origen; el Hijo "
            "recibe del Padre todo cuanto tiene, también el ser, con Él, principio del Espíritu. "
            "Cristo promete enviarlo de parte del Padre (Jn 15,26)."
        ),
    },
    {
        "id": "purgatorio",
        "categoria": "IX · El Purgatorio",
        "imagen": "purgatorio.jpg",
        "leyenda": "Fig. IX · Las almas que se purifican",
        "pregunta": (
            "Un valdense te desafía: «No existe el purgatorio; al morir el alma va al cielo o al "
            "infierno sin más, y rezar por los difuntos es inútil». ¿Qué respondes?"
        ),
        "opciones": [
            "Al morir el alma va al cielo o al infierno sin más; rezar por los difuntos no sirve.",
            "Las almas duermen sin conciencia hasta el juicio final y nadie puede ayudarlas.",
            "El purgatorio es un lugar donde los condenados terminan por salvarse tras largos castigos.",
            R_PURGATORIO,
        ],
        "correcta_texto": R_PURGATORIO,
        "exito": "¡Bien razonado! Has defendido la comunión con los fieles difuntos.",
        "explicacion": (
            "Lyon II (1274) y Florencia (1439) enseñaron que las almas de quienes mueren en la caridad "
            "de Dios, sin haber satisfecho plenamente por sus faltas, se purifican tras la muerte, y que "
            "los sufragios de los fieles —misas, oraciones, limosnas— les aprovechan. La Escritura lo "
            "anticipa en la oración por los difuntos de Judas Macabeo (2 Mac 12,45) y en las palabras de "
            "San Pablo sobre quien se salva pasando por el fuego (1 Cor 3,15)."
        ),
    },
    {
        "id": "presencia_real",
        "categoria": "X · La Presencia Real",
        "imagen": "presencia.jpg",
        "leyenda": "Fig. X · La hostia partida",
        "pregunta": (
            "Un clérigo wiclefita te objeta: «Al partir la hostia se parte el Cuerpo de Cristo; "
            "y quien comulga solo bajo la especie del pan recibe únicamente medio Cristo». "
            "¿Qué respondes?"
        ),
        "opciones": [
            "Cristo se divide al partir la hostia: cada fragmento contiene solo una parte de Él.",
            "Bajo el pan solo está el Cuerpo y bajo el vino solo la Sangre; quien toma una especie recibe medio Cristo.",
            "Cristo está presente solo mientras dura la celebración y se retira al terminar.",
            R_PRESENCIA,
        ],
        "correcta_texto": R_PRESENCIA,
        "exito": "¡Magnífico! Has defendido la presencia entera de Cristo en cada especie.",
        "explicacion": (
            "Santo Tomás enseña (Suma Teológica III, q. 76) que Cristo entero está bajo cada especie y "
            "bajo cada parte de ella una vez dividida: la división afecta a los accidentes, no a Cristo, "
            "que es impasible. El Concilio de Constanza (1415), al condenar los errores de Wiclef, "
            "confirmó que quien comulga bajo una sola especie recibe a Cristo completo."
        ),
    },
]

_CAMPOS_PREGUNTA = {"id", "categoria", "pregunta", "opciones",
                    "correcta_texto", "exito", "explicacion"}


def _cargar_extra() -> list[dict]:
    """Lee ARCHIVO_EXTRA (lista de preguntas con el mismo formato). Ignora las inválidas."""
    if not os.path.isfile(ARCHIVO_EXTRA):
        return []
    try:
        with open(ARCHIVO_EXTRA, encoding="utf-8") as f:
            datos = json.load(f)
    except (OSError, ValueError):
        return []
    if not isinstance(datos, list):
        return []

    ids = {p["id"] for p in PREGUNTAS_BASE}
    validas = []
    for p in datos:
        if not isinstance(p, dict) or not _CAMPOS_PREGUNTA <= set(p):
            continue
        ops = p["opciones"]
        if (not isinstance(ops, list) or not 2 <= len(ops) <= 4
                or p["correcta_texto"] not in ops or p["id"] in ids):
            continue
        ids.add(p["id"])
        validas.append(p)
    return validas


PREGUNTAS = PREGUNTAS_BASE + _cargar_extra()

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
    "racha": 0,
    "mejor_racha": 0,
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


def _construir_partida() -> list[dict]:
    total = min(PREGUNTAS_POR_PARTIDA, len(PREGUNTAS))
    partida = []
    for preg in random.sample(PREGUNTAS, total):
        opciones = list(preg["opciones"])
        correcta_texto = preg["correcta_texto"]
        random.shuffle(opciones)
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
        st.session_state["racha"] += 1
        st.session_state["mejor_racha"] = max(
            st.session_state["mejor_racha"], st.session_state["racha"]
        )
        racha = st.session_state["racha"]
        bono = BONO_RACHA if racha >= 2 else 0

        st.session_state["sabiduria"] = min(
            100, st.session_state["sabiduria"] + SAB_ACIERTO + bono
        )
        st.session_state["fe"] = min(100, st.session_state["fe"] + FE_ACIERTO)
        st.session_state["aciertos"] += 1
        st.session_state["resultado"] = {
            "tipo": "acierto",
            "texto": preg["exito"],
            "explicacion": preg["explicacion"],
            "bono": bono,
            "racha": racha,
        }
        if racha >= 2:
            st.session_state["toast"] = f"✦ Racha de {racha} aciertos"
            st.session_state["toast_icon"] = "🔥"
        else:
            st.session_state["toast"] = "✦ La Verdad te sostiene"
            st.session_state["toast_icon"] = "📜"
        st.session_state["historial"].append(
            {"categoria": preg["categoria"], "acierto": True}
        )
    else:
        st.session_state["racha"] = 0
        st.session_state["fe"] = max(0, st.session_state["fe"] - FE_FALLO)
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


# ----------------------------------------------------------------------
#  COMPONENTES
# ----------------------------------------------------------------------
def consumir_toast():
    if st.session_state.get("toast"):
        st.toast(st.session_state["toast"],
                 icon=st.session_state.get("toast_icon") or "📜")
        st.session_state["toast"] = None
        st.session_state["toast_icon"] = None


def barra_atributos():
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


def indicador_racha():
    racha = st.session_state["racha"]
    if racha >= 2:
        st.markdown(
            f"<div class='racha'>🔥 RACHA DE {racha} ACIERTOS · +{BONO_RACHA} SABIDURÍA</div>",
            unsafe_allow_html=True,
        )


def _nombres_de_catedras() -> str:
    nombres = [p["categoria"].split("·", 1)[-1].strip().lower() for p in PREGUNTAS]
    return " · ".join(nombres)


def render_inicio():
    fondo_pantalla_inicio()

    st.markdown(
        "<div style='text-align:center; font-family:Cinzel,serif; font-size:0.78rem; "
        "letter-spacing:0.35em; color:#a8905e; margin-bottom:0.2rem;'>"
        f"SALMANTICA · A.D. {ANIO_ROMANO}</div>",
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
            <p style="color:#a8905e; font-style:italic;">Cátedras del pool: {_nombres_de_catedras()}.</p>
            <p style="color:#a8905e; font-style:italic;">Sabiduría 0 &nbsp;·&nbsp; Fe 100
            &nbsp;·&nbsp; Preguntas restantes {PREGUNTAS_POR_PARTIDA}
            &nbsp;·&nbsp; Racha: +{BONO_RACHA} de Sabiduría desde el segundo acierto seguido</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")
    boton("⚔  Aceptar el desafío", on_click=iniciar_examen, primario=True)


def render_resultado():
    r = st.session_state["resultado"]

    if r["tipo"] == "acierto":
        bono = r.get("bono", 0)
        extra = f" · Racha ×{r['racha']} (+{bono})" if bono else ""
        st.markdown(
            f"""
            <div class="pergamino acierto" role="status" aria-live="polite">
                <div class="pregunta-titulo" style="color:#9fe0a0; border-bottom-color:#3f6b3f;">
                    ✦ ACIERTO
                </div>
                <p style="color:#f0d59a;">{r['texto']}</p>
                <p style="font-size:0.98rem; color:#cdbb96;">{r['explicacion']}</p>
                <p class="firma">+{SAB_ACIERTO + bono} de Sabiduría · +{FE_ACIERTO} de Fe{extra}</p>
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
                <p class="firma">−{FE_FALLO} de Fe · Racha rota</p>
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

    st.markdown(
        f"<p style='text-align:center; letter-spacing:0.25em; color:#a08a63; "
        f"font-size:0.82rem; margin-top:0.4rem;'>DISPUTA {indice + 1} DE {len(partida)}"
        f" &nbsp;·&nbsp; RESTANTES: {st.session_state['preguntas_restantes']}</p>",
        unsafe_allow_html=True,
    )
    puntos_restantes()
    indicador_racha()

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
        f"Mejor racha {st.session_state['mejor_racha']} · "
        f"Sin examinar {st.session_state['preguntas_restantes']}</div>",
        unsafe_allow_html=True,
    )

    barra_atributos()
    st.write("")

    imagen(IMAGEN_FINAL, leyenda="El Maestro dicta sentencia", centrada=True)
    st.write("")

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
consumir_toast()

slot_audio = st.empty()
musica_de_fondo(slot_audio)      # en cada ejecución, siempre idéntico

if st.session_state["pantalla"] == "inicio":
    render_inicio()
elif st.session_state["pantalla"] == "examen":
    render_examen()
else:
    render_final()
```

Instrucciones finales:

1. Copia todo este código.
2. Ve a tu archivo app.py en GitHub y dale al lápiz para editar.
3. Borra todo y pega esto.
4. Dale a Commit changes.
5. ¡Abre tu juego y disfruta de la experiencia completa con música! 🎵⚔️📜