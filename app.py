import base64
import random

import streamlit as st

# ======================================================================
#  EL DEBATE DE SALAMANCA  ·  RPG de texto teológico (año 1499)
#  v2 · finales múltiples, barajado, caché de imágenes y accesibilidad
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
    color: #a8905e;            /* WCAG AA: subido desde #8d7448 */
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
#  RECURSOS GRÁFICOS · imágenes en la raíz del repositorio
# ----------------------------------------------------------------------
IMAGEN_INICIO = "salamanca.jpg"   # fondo a pantalla completa
IMAGEN_FINAL = "maestro.jpg"      # veredicto del maestro


@st.cache_data(show_spinner=False)
def _b64_imagen(ruta: str) -> str:
    """Codifica la imagen en base64 una sola vez (cacheada)."""
    with open(ruta, "rb") as f:
        return base64.b64encode(f.read()).decode()


def fondo_pantalla_inicio():
    """`salamanca.jpg` como fondo total con filtro oscuro para legibilidad."""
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


def imagen_enmarcada(ruta: str):
    """Dibuja una imagen local dentro del marco medieval (silenciosa si falta)."""
    if not ruta:
        return
    try:
        st.markdown("<div class='marco-img'>", unsafe_allow_html=True)
        st.image(ruta, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)
    except Exception:
        # Si el archivo no existe, dejamos el hueco sin romper el juego.
        pass


# ----------------------------------------------------------------------
#  BANCO DE PREGUNTAS · cada pregunta porta su propia imagen
#  (así el barajado no rompe la correspondencia imagen ↔ pregunta)
# ----------------------------------------------------------------------
PREGUNTAS = [
    {
        "categoria": "I · La Santísima Trinidad",
        "imagen": "hereje.jpg",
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
        "imagen": "eucaristia.jpg",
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
        "imagen": "maestro.jpg",   # el Maestro = la Autoridad que preside el examen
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
    "orden": None,        # orden barajado de preguntas
    "toast": None,        # micro-feedback
    "toast_icon": None,
}

for _clave, _valor in DEFAULTS.items():
    if _clave not in st.session_state:
        st.session_state[_clave] = _valor

# Barajado inicial (rejugabilidad): se genera una vez por partida.
if st.session_state["orden"] is None:
    st.session_state["orden"] = random.sample(range(len(PREGUNTAS)), len(PREGUNTAS))

# ----------------------------------------------------------------------
#  FUNCIONES DE ESTADO
# ----------------------------------------------------------------------
def reiniciar_partida():
    for k, v in DEFAULTS.items():
        st.session_state[k] = v
    # Nuevo barajado inmediato para la siguiente partida.
    st.session_state["orden"] = random.sample(range(len(PREGUNTAS)), len(PREGUNTAS))


def iniciar_examen():
    st.session_state["pantalla"] = "examen"


def siguiente_pregunta():
    st.session_state["indice"] += 1
    st.session_state["resultado"] = None
    # Fin por agotar preguntas o por perder toda la Fe.
    if (st.session_state["indice"] >= len(PREGUNTAS)
            or st.session_state["fe"] <= 0):
        st.session_state["pantalla"] = "final"


def responder(indice_opcion: int):
    idx_real = st.session_state["orden"][st.session_state["indice"]]
    preg = PREGUNTAS[idx_real]
    correcta = preg["correcta"]

    elegido = f"{'ABCD'[indice_opcion]}) {preg['opciones'][indice_opcion]}"
    correcta_txt = f"{'ABCD'[correcta]}) {preg['opciones'][correcta]}"

    if indice_opcion == correcta:
        st.session_state["sabiduria"] = min(100, st.session_state["sabiduria"] + 30)
        st.session_state["fe"] = min(100, st.session_state["fe"] + 5)  # respiro narrativo
        st.session_state["aciertos"] += 1
        st.session_state["resultado"] = {
            "tipo": "acierto",
            "texto": preg["exito"],
            "explicacion": preg["explicacion"],
        }
        st.session_state["toast"] = "✦ La Verdad te sostiene"
        st.session_state["toast_icon"] = "📜"
    else:
        # -35 calibrado: fallar las TRES preguntas agota la Fe (100 → 65 → 30 → 0),
        # haciendo por fin alcanzable el final "Has perdido la fe".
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

    st.session_state["preguntas_restantes"] = max(
        0, st.session_state["preguntas_restantes"] - 1
    )
    # Ya no saltamos directo al final: dejamos ver la última explicación
    # y el jugador avanza con "Continuar" (siguiente_pregunta decide el final).


# ----------------------------------------------------------------------
#  COMPONENTES
# ----------------------------------------------------------------------
def barra_atributos():
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("<span class='atributo'>📜 Sabiduría</span>", unsafe_allow_html=True)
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

    st.markdown(
        """
        <div class="pergamino" role="region" aria-label="Presentación de Fray Julián">
            <p><strong>Fray Julián de Toledo</strong>, 24 años, arrodillado ante su maestro
            en el patio de las Escuelas Mayores. El aire huele a incienso y a pergamino viejo.
            Tres preguntas —barajadas en cada partida— decidirán si eres digno de partir
            hacia los reinos herejes.</p>
            <p style="color:#a8905e; font-style:italic;">Sabiduría 0 &nbsp;·&nbsp; Fe 100
            &nbsp;·&nbsp; Preguntas restantes 3</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")
    st.button("⚔  Aceptar el desafío", use_container_width=True, on_click=iniciar_examen)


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

    # Micro-feedback tipográfico (una sola vez).
    if st.session_state.get("toast"):
        st.toast(
            st.session_state["toast"],
            icon=st.session_state.get("toast_icon") or "📜",
        )
        st.session_state["toast"] = None
        st.session_state["toast_icon"] = None

    # Guarda de seguridad
    if indice >= len(PREGUNTAS):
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
        f"font-size:0.82rem; margin-top:0.4rem;'>PREGUNTA {indice + 1} DE {len(PREGUNTAS)}"
        f" &nbsp;·&nbsp; RESTANTES: {st.session_state['preguntas_restantes']}</p>",
        unsafe_allow_html=True,
    )

    # Aviso de última pregunta (usa preguntas_restantes de forma significativa).
    if st.session_state["preguntas_restantes"] == 1 and st.session_state["resultado"] is None:
        st.markdown(
            "<p style='text-align:center; color:#e0b95f; letter-spacing:0.3em; "
            "font-size:0.8rem; margin-top:-0.2rem;'>⚜ &nbsp;ÚLTIMA PREGUNTA&nbsp; ⚜</p>",
            unsafe_allow_html=True,
        )

    idx_real = st.session_state["orden"][indice]
    preg = PREGUNTAS[idx_real]

    # Imagen temática (viaja con la pregunta, sobrevive al barajado).
    imagen_enmarcada(preg.get("imagen"))

    st.write("")

    if st.session_state["resultado"] is not None:
        render_resultado()
        st.write("")
        etiqueta = "⚖  Recibir el juicio" if st.session_state["fe"] <= 0 else "➜ Continuar"
        st.button(etiqueta, use_container_width=True, on_click=siguiente_pregunta)
    else:
        st.markdown(
            f"<div class='pergamino' role='region' aria-label='Enunciado de la pregunta'>"
            f"<span class='adorno' aria-hidden='true'>❦</span>"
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
    fe = st.session_state["fe"]
    sab = st.session_state["sabiduria"]
    aciertos = st.session_state["aciertos"]

    st.markdown(
        "<div style='text-align:center; font-family:Cinzel,serif; font-size:1.35rem; "
        "color:#d9b45e; letter-spacing:0.18em;'>EL JUICIO DEL MAESTRO</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<div style='text-align:center; color:#a8905e; letter-spacing:0.2em; "
        "font-size:0.8rem; margin-bottom:1.2rem;'>"
        f"Sabiduría {sab} · Fe {fe} · Aciertos {aciertos}/{len(PREGUNTAS)} · "
        f"Fallos {st.session_state['fallos']}/{len(PREGUNTAS)} · "
        f"Restantes {st.session_state['preguntas_restantes']}</div>",
        unsafe_allow_html=True,
    )

    barra_atributos()
    st.write("")

    # Retrato del maestro, centrado y con ancho contenido.
    try:
        col_izq, col_cen, col_der = st.columns([1, 2, 1])
        with col_cen:
            imagen_enmarcada(IMAGEN_FINAL)
        st.write("")
    except Exception:
        pass

    # ---- Cuatro desenlaces ----
    if fe <= 0:
        titulo = "HAS PERDIDO LA FE"
        mensaje = "Has dudado demasiado. Regresa al convento a estudiar las Escrituras."
        clase = "fallo"
        adorno = "✝"
    elif aciertos == len(PREGUNTAS):          # sab == 90 y fe == 100
        titulo = "APROBADO CON HONORES"
        mensaje = ("El maestro se pone en pie, con los ojos húmedos: «¡Magistral, Fray Julián! "
                   "En mis largos años de cátedra jamás vi tal dominio de la doctrina sagrada. "
                   "Toma mi bendición y mi báculo; parte sin temor, pues la Verdad camina contigo».")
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

    st.write("")
    st.button("↻ Volver a empezar", use_container_width=True, on_click=reiniciar_partida)


# ----------------------------------------------------------------------
#  ENRUTADOR PRINCIPAL
# ----------------------------------------------------------------------
if st.session_state["pantalla"] == "inicio":
    render_inicio()
elif st.session_state["pantalla"] == "examen":
    render_examen()
else:
    render_final()
