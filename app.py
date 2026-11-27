```python
import base64

import streamlit as st

# ======================================================================
#  EL DEBATE DE SALAMANCA  ·  RPG de texto teológico (año 1499)
# ======================================================================

st.set_page_config(
    page_title="El Debate de Salamanca",
    page_icon="📜",
    layout="centered",
    initial_sidebar_state="collapsed",
)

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
    padding-bottom: 4rem;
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
    color: #8d7448;
    font-size: 0.86rem;
    letter-spacing: 0.06em;
    margin-top: 0.9rem;
}

.adorno {
    display: block;
    text-align: center;
    color: #8a6a33;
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
div.stButton > button:focus:not(:active) {
    border-color: #d9b45e;
    color: #fff3d0;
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
.marco-img img {
    border: 1px solid #6d5228 !important;
    border-radius: 5px !important;
    filter: brightness(0.82) sepia(0.18) contrast(1.05) saturate(0.9);
    box-shadow: 0 8px 28px rgba(0, 0, 0, 0.6);
}
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)

# ----------------------------------------------------------------------
#  RECURSOS GRÁFICOS · imágenes subidas a la raíz del repositorio
# ----------------------------------------------------------------------
IMAGENES_PREGUNTA = {
    0: "hereje.jpg",       # I · La Santísima Trinidad
    1: "eucaristia.jpg",   # II · La Sagrada Eucaristía
    2: None,               # III · La Autoridad de la Iglesia (sin imagen)
}

IMAGEN_INICIO = "salamanca.jpg"
IMAGEN_FINAL = "maestro.jpg"


def _b64_imagen(ruta: str) -> str:
    """Devuelve la imagen local codificada en base64 (para CSS)."""
    with open(ruta, "rb") as f:
        return base64.b64encode(f.read()).decode()


def fondo_pantalla_inicio():
    """
    Pinta `salamanca.jpg` como fondo a pantalla completa con un filtro oscuro
    para que el texto dorado del pergamino siga siendo legible.
    Si el archivo no existe, cae de forma segura a `st.image`.
    """
    try:
        data = _b64_imagen(IMAGEN_INICIO)
    except Exception:
        try:
            st.image(IMAGEN_INICIO, use_container_width=True)
        except Exception:
            pass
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
#  BANCO DE PREGUNTAS · Apologética de nivel medio
# ----------------------------------------------------------------------
PREGUNTAS = [
    {
        "categoria": "I · La Santísima Trinidad",
        "pregunta": (
            "Un hereje arriano discute contigo en el patio de las Escuelas Mayores y sostiene: "
            "«Jesús es una criatura excelsa, la primera de todas, pero no es Dios». "
            "¿Cuál es tu respuesta conforme a la fe de Nicea?"
        ),
        "opciones": [
            "El Hijo es una criatura excelsa, superior a los ángeles, pero no Dios.",
            "El Hijo es «consubstancial» (homoousios) al Padre: engendrado, no creado, "
            "verdadero Dios de verdadero Dios.",
            "El Padre y el Hijo son dos dioses unidos por la caridad.",
            "El Hijo es una emanación del Espíritu Santo, subordinada al Padre.",
        ],
        "correcta": 1,
        "exito": "¡Bien, Fray Julián! Has defendido la consustancialidad del Hijo.",
        "explicacion": (
            "En el Concilio de Nicea (325) la Iglesia confesó que el Hijo es <em>homoousios</em> "
            "—de una misma sustancia— que el Padre, «engendrado, no creado». Negar la divinidad de Cristo "
            "(arrianismo) equivale a negar que Dios mismo nos haya salvado: solo Dios puede redimir."
        ),
    },
    {
        "categoria": "II · La Sagrada Eucaristía",
        "pregunta": (
            "Un adversario te interrumpe: «En la Cena el pan no es más que un símbolo, "
            "un memorial que nos recuerda la muerte del Señor». ¿Qué respondes?"
        ),
        "opciones": [
            "El pan es solo un signo que nos recuerda la Última Cena.",
            "Cristo está presente únicamente en la asamblea reunida en su nombre.",
            "Por la transubstanciación, todo el pan se convierte en el Cuerpo de Cristo; "
            "permanecen solo los accidentes.",
            "El pan se destruye y queda una apariencia vacía sin realidad alguna.",
        ],
        "correcta": 2,
        "exito": "¡Exacto! Has distinguido con precisión la sustancia de los accidentes.",
        "explicacion": (
            "La transubstanciación —definida en el Lateranense IV (1215) y confirmada en Trento— "
            "significa que toda la sustancia del pan se convierte en la sustancia del Cuerpo de Cristo, "
            "permaneciendo únicamente los accidentes sensibles. «Esto es mi Cuerpo» (Lc 22,19) "
            "no es metáfora ni simple memorial."
        ),
    },
    {
        "categoria": "III · La Autoridad de la Iglesia",
        "pregunta": (
            "El maestro de los herejes te desafía ante el tribunal: «Basta la sola Escritura; "
            "no necesitamos Tradición ni Magisterio. ¡La Iglesia es una invención humana!». "
            "¿Cómo respondes?"
        ),
        "opciones": [
            "Cada fiel debe interpretar la Escritura según su propio juicio, sin someterse a nadie.",
            "La Iglesia es una institución humana que estorba la libertad del Evangelio.",
            "La Escritura y la Tradición no guardan relación alguna entre sí.",
            "La Tradición apostólica y el Magisterio, junto a la Escritura, "
            "transmiten fielmente la Revelación.",
        ],
        "correcta": 3,
        "exito": "¡Magistral! Has defendido la Tradición apostólica y el Magisterio.",
        "explicacion": (
            "La Revelación nos llega por la Escritura y la Tradición, custodiadas por el Magisterio "
            "de la Iglesia —así lo enseñó el Concilio de Trento—. La Iglesia no es una invención humana: "
            "fue fundada por Cristo sobre Pedro (Mt 16,18) y es «columna y fundamento de la verdad» (1 Tim 3,15)."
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
    "preguntas_restantes": 3,
    "indice": 0,
    "resultado": None,
    "aciertos": 0,
    "fallos": 0,
}

for _clave, _valor in DEFAULTS.items():
    if _clave not in st.session_state:
        st.session_state[_clave] = _valor

# ----------------------------------------------------------------------
#  FUNCIONES DE ESTADO
# ----------------------------------------------------------------------
def reiniciar_partida():
    for k, v in DEFAULTS.items():
        st.session_state[k] = v


def iniciar_examen():
    st.session_state.pantalla = "examen"


def siguiente_pregunta():
    st.session_state.indice += 1
    st.session_state.resultado = None
    if st.session_state.indice >= len(PREGUNTAS):
        st.session_state.pantalla = "final"


def responder(indice_opcion: int):
    preg = PREGUNTAS[st.session_state.indice]
    correcta = preg["correcta"]

    elegido = f"{'ABCD'[indice_opcion]}) {preg['opciones'][indice_opcion]}"
    correcta_txt = f"{'ABCD'[correcta]}) {preg['opciones'][correcta]}"

    if indice_opcion == correcta:
        st.session_state.sabiduria = min(100, st.session_state.sabiduria + 30)
        st.session_state.aciertos += 1
        st.session_state.resultado = {
            "tipo": "acierto",
            "texto": preg["exito"],
            "explicacion": preg["explicacion"],
        }
    else:
        st.session_state.fe = max(0, st.session_state.fe - 30)
        st.session_state.fallos += 1
        st.session_state.resultado = {
            "tipo": "fallo",
            "elegido": elegido,
            "correcta": correcta_txt,
            "explicacion": preg["explicacion"],
        }

    st.session_state.preguntas_restantes = max(
        0, st.session_state.preguntas_restantes - 1
    )

    if st.session_state.fe <= 0:
        st.session_state.pantalla = "final"


# ----------------------------------------------------------------------
#  COMPONENTES
# ----------------------------------------------------------------------
def barra_atributos():
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("<span class='atributo'>📜 Sabiduría</span>", unsafe_allow_html=True)
        st.progress(min(max(st.session_state.sabiduria, 0), 100) / 100)
        st.markdown(
            f"<div class='cifra'>{st.session_state.sabiduria} / 100</div>",
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown("<span class='atributo'>✝ Fe</span>", unsafe_allow_html=True)
        st.progress(min(max(st.session_state.fe, 0), 100) / 100)
        st.markdown(
            f"<div class='cifra'>{st.session_state.fe} / 100</div>",
            unsafe_allow_html=True,
        )


def render_inicio():
    # 1) Fondo a pantalla completa con salamanca.jpg + filtro oscuro
    fondo_pantalla_inicio()

    st.markdown(
        "<div style='text-align:center; font-family:Cinzel,serif; font-size:0.78rem; "
        "letter-spacing:0.35em; color:#8a6a33; margin-bottom:0.2rem;'>"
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
        <div class="pergamino">
            <span class="adorno">❦</span>
            <p class="maestro">«Date prisa, hermano, el tiempo corre. Los herejes se multiplican
            y necesitamos hombres con conocimiento teológico.</p>
            <p class="maestro">Si quieres ir a la misión, primero debes demostrar que dominas
            la apologética.»</p>
            <p class="firma">— El Maestro de las Escuelas · Universidad de Salamanca</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="pergamino">
            <p><strong>Fray Julián de Toledo</strong>, 24 años, arrodillado ante su maestro
            en el patio de las Escuelas Mayores. El aire huele a incienso y a pergamino viejo.
            Tres preguntas decidirán si eres digno de partir hacia los reinos herejes.</p>
            <p style="color:#9c8659; font-style:italic;">Sabiduría 0 &nbsp;·&nbsp; Fe 100
            &nbsp;·&nbsp; Preguntas restantes 3</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")
    st.button("⚔  Aceptar el desafío", use_container_width=True, on_click=iniciar_examen)


def render_resultado():
    r = st.session_state.resultado

    if r["tipo"] == "acierto":
        st.markdown(
            f"""
            <div class="pergamino acierto">
                <div class="pregunta-titulo" style="color:#9fe0a0; border-bottom-color:#3f6b3f;">
                    ✦ ACIERTO
                </div>
                <p style="color:#f0d59a;">{r['texto']}</p>
                <p style="font-size:0.98rem; color:#cdbb96;">{r['explicacion']}</p>
                <p class="firma">+30 de Sabiduría</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"""
            <div class="pergamino fallo">
                <div class="pregunta-titulo" style="color:#e88a7a; border-bottom-color:#6b2f2f;">
                    ✖ HAS FALLADO
                </div>
                <p style="color:#e3d3b4;">Elegiste: <em>{r['elegido']}</em></p>
                <p style="color:#d9b45e; margin-top:0.6rem;">
                    <strong>Respuesta correcta:</strong> {r['correcta']}</p>
                <p style="font-size:0.98rem; color:#cdbb96;">{r['explicacion']}</p>
                <p class="firma">−30 de Fe</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_examen():
    indice = st.session_state.indice

    # Guarda de seguridad
    if indice >= len(PREGUNTAS):
        st.session_state.pantalla = "final"
        st.rerun()

    st.markdown(
        "<div style='text-align:center; font-family:Cinzel,serif; font-size:1.3rem; "
        "color:#d9b45e; letter-spacing:0.12em;'>EL EXAMEN DE APOLOGÉTICA</div>"
        "<div style='text-align:center; color:#8d7448; letter-spacing:0.22em; "
        "font-size:0.78rem; margin-top:0.3rem;'>FRAY JULIÁN · TRIBUNAL DE SALAMANCA</div>",
        unsafe_allow_html=True,
    )

    st.write("")
    barra_atributos()

    st.markdown(
        f"<p style='text-align:center; letter-spacing:0.25em; color:#a08a63; "
        f"font-size:0.82rem; margin-top:0.4rem;'>PREGUNTA {indice + 1} DE {len(PREGUNTAS)}"
        f" &nbsp;·&nbsp; RESTANTES: {st.session_state.preguntas_restantes}</p>",
        unsafe_allow_html=True,
    )

    # 2) Imagen temática según la pregunta actual
    ruta_img = IMAGENES_PREGUNTA.get(indice)
    if ruta_img:
        try:
            st.markdown("<div class='marco-img'>", unsafe_allow_html=True)
            st.image(ruta_img, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)
        except Exception:
            # Si la imagen no se encuentra, dejamos el espacio vacío sin romper el juego
            pass

    st.write("")

    if st.session_state.resultado is not None:
        render_resultado()
        st.write("")
        st.button("➜ Continuar", use_container_width=True, on_click=siguiente_pregunta)
    else:
        preg = PREGUNTAS[indice]
        st.markdown(
            f"<div class='pergamino'>"
            f"<span class='adorno'>❦</span>"
            f"<div class='pregunta-titulo'>{preg['categoria']}</div>"
            f"<div class='pregunta-texto'>{preg['pregunta']}</div>"
            f"</div>",
            unsafe_allow_html=True,
        )
        st.write("")
        for i, opcion in enumerate(preg["opciones"]):
            letra = "ABCD"[i]
            st.button(
                f"{letra})  {opcion}",
                key=f"opcion_{indice}_{i}",
                use_container_width=True,
                on_click=responder,
                args=(i,),
            )


def render_final():
    fe = st.session_state.fe
    sab = st.session_state.sabiduria

    st.markdown(
        "<div style='text-align:center; font-family:Cinzel,serif; font-size:1.35rem; "
        "color:#d9b45e; letter-spacing:0.18em;'>EL JUICIO DEL MAESTRO</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<div style='text-align:center; color:#8d7448; letter-spacing:0.2em; "
        "font-size:0.8rem; margin-bottom:1.2rem;'>"
        f"Sabiduría {sab} · Fe {fe} · Aciertos {st.session_state.aciertos}/3 · "
        f"Fallos {st.session_state.fallos}/3</div>",
        unsafe_allow_html=True,
    )

    barra_atributos()
    st.write("")

    # 3) maestro.jpg centrada y con ancho máximo antes del veredicto
    try:
        col_izq, col_cen, col_der = st.columns([1, 2, 1])
        with col_cen:
            st.markdown("<div class='marco-img'>", unsafe_allow_html=True)
            st.image(IMAGEN_FINAL, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)
        st.write("")
    except Exception:
        pass

    if fe <= 0:
        titulo = "HAS PERDIDO LA FE"
        mensaje = "Has dudado demasiado. Regresa al convento a estudiar las Escrituras."
        clase = "fallo"
        adorno = "✝"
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
        <div class="pergamino {clase}">
            <span class="adorno">{adorno}</span>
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

    st.write("")
    st.button("↻ Volver a empezar", use_container_width=True, on_click=reiniciar_partida)


# ----------------------------------------------------------------------
#  ENRUTADOR PRINCIPAL
# ----------------------------------------------------------------------
if st.session_state.pantalla == "inicio":
    render_inicio()
elif st.session_state.pantalla == "examen":
    render_examen()
else:
    render_final()
```