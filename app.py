import json
import logging
from pathlib import Path

import streamlit as st

from utils.ia import consultar_medicamento, consultar_sintoma


# =========================================================
# CONFIGURACIÓN GENERAL DE STREAMLIT
# =========================================================

st.set_page_config(
    page_title="FarmaIA",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# =========================================================
# RUTAS DEL PROYECTO
# =========================================================

# Archivo externo con todos los estilos visuales.
CSS_PATH = Path("Css/style.css")

# Archivo JSON con las farmacias demostrativas.
FARMACIAS_PATH = Path("data/farmacia.json")


# =========================================================
# CONFIGURACIÓN DE LOGS
# =========================================================

# Los errores técnicos se muestran en la terminal,
# pero no se exponen directamente al usuario.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# =========================================================
# LÍMITES DE LAS CONSULTAS
# =========================================================

MAX_CARACTERES_MEDICAMENTO = 80
MAX_CARACTERES_SINTOMA = 500


# =========================================================
# RENDERIZADO DE HTML PERSONALIZADO
# =========================================================

def mostrar_html(contenido):
    """
    Renderiza HTML directamente dentro de Streamlit.

    Utilizamos st.html() en lugar de st.markdown()
    porque nuestro contenido es HTML puro y no Markdown.

    De esta manera evitamos que etiquetas como <div>,
    <nav>, <section> o <h1> aparezcan como bloques de código.
    """

    st.html(contenido)


# =========================================================
# CARGA DEL CSS EXTERNO
# =========================================================

def cargar_css():
    """
    Carga los estilos visuales desde css/style.css.

    El CSS permanece separado de app.py para mantener:
    - app.py: lógica y estructura de la aplicación.
    - style.css: diseño visual.

    De esta forma el proyecto queda más ordenado y profesional.
    """

    # Verificamos que el archivo exista.
    if not CSS_PATH.exists():
        st.error(
            "No se encontró el archivo css/style.css."
        )
        st.stop()

    # Leemos todo el contenido del archivo CSS.
    css = CSS_PATH.read_text(
        encoding="utf-8"
    )

    # Insertamos los estilos en la aplicación Streamlit.
    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True
    )


# Cargamos los estilos antes de construir la interfaz.
cargar_css()

# =========================================================
# NORMALIZACIÓN DE ENTRADAS
# =========================================================

def normalizar_consulta(consulta):
    """
    Limpia la consulta ingresada por el usuario.

    Ejemplo:

    '   dolor    de cabeza   '

    pasa a:

    'dolor de cabeza'
    """

    return " ".join(
        consulta.strip().split()
    )


# =========================================================
# VALIDACIÓN DE MEDICAMENTOS
# =========================================================

def validar_medicamento(consulta):
    """
    Valida el texto ingresado como medicamento.

    Devuelve:

    - estado de validación
    - mensaje de error
    - consulta normalizada
    """

    consulta_limpia = normalizar_consulta(
        consulta
    )

    if not consulta_limpia:

        return (
            False,
            "Ingresá el nombre de un medicamento.",
            consulta_limpia
        )

    if len(consulta_limpia) < 3:

        return (
            False,
            "El nombre del medicamento debe tener al menos 3 caracteres.",
            consulta_limpia
        )

    if len(consulta_limpia) > MAX_CARACTERES_MEDICAMENTO:

        return (
            False,
            f"La consulta no puede superar "
            f"{MAX_CARACTERES_MEDICAMENTO} caracteres.",
            consulta_limpia
        )

    if not any(
        caracter.isalpha()
        for caracter in consulta_limpia
    ):

        return (
            False,
            "Ingresá un nombre de medicamento válido.",
            consulta_limpia
        )

    return True, "", consulta_limpia


# =========================================================
# VALIDACIÓN DE SÍNTOMAS
# =========================================================

def validar_sintoma(consulta):
    """
    Valida la descripción ingresada como síntoma.
    """

    consulta_limpia = normalizar_consulta(
        consulta
    )

    if not consulta_limpia:

        return (
            False,
            "Describí brevemente el síntoma.",
            consulta_limpia
        )

    if len(consulta_limpia) < 5:

        return (
            False,
            "La descripción del síntoma es demasiado corta.",
            consulta_limpia
        )

    if len(consulta_limpia) > MAX_CARACTERES_SINTOMA:

        return (
            False,
            f"La descripción no puede superar "
            f"{MAX_CARACTERES_SINTOMA} caracteres.",
            consulta_limpia
        )

    if not any(
        caracter.isalpha()
        for caracter in consulta_limpia
    ):

        return (
            False,
            "Ingresá una descripción válida del síntoma.",
            consulta_limpia
        )

    return True, "", consulta_limpia


# =========================================================
# MANEJO DE ERRORES
# =========================================================

def mostrar_error_consulta(
    error,
    tipo_consulta
):
    """
    Registra el error técnico en la terminal.

    Al usuario solamente se le muestra un mensaje sencillo.
    """

    logger.exception(
        "Error durante la consulta de %s: %s",
        tipo_consulta,
        error
    )

    st.error(
        "No fue posible completar la consulta en este momento."
    )

    st.caption(
        "Verificá tu conexión e intentá nuevamente "
        "en unos instantes."
    )


# =========================================================
# CARGA DE FARMACIAS
# =========================================================

def cargar_farmacias():
    """
    Carga las farmacias almacenadas en farmacia.json.
    """

    try:

        with open(
            FARMACIAS_PATH,
            "r",
            encoding="utf-8"
        ) as archivo:

            return json.load(archivo)

    except (
        FileNotFoundError,
        json.JSONDecodeError
    ):

        return []


# =========================================================
# VISUALIZACIÓN DE FARMACIAS
# =========================================================

def mostrar_farmacias():
    """
    Muestra las farmacias de referencia.

    Los datos son demostrativos y no representan
    información comercial en tiempo real.
    """

    mostrar_html("""
        <div class="section-heading">

            <span class="section-eyebrow">
                INFORMACIÓN COMPLEMENTARIA
            </span>

            <h2>
                Farmacias de referencia
            </h2>

            <p>
                Información simulada utilizada exclusivamente
                para demostrar una funcionalidad adicional
                de FarmaIA.
            </p>

        </div>
    """)

    mostrar_html("""
        <div class="helper-message">
            Los datos son demostrativos.
            FarmaIA no verifica stock, precios ni disponibilidad real.
        </div>
    """)

    farmacias = cargar_farmacias()

    if not farmacias:

        st.warning(
            "No se encontraron farmacias para mostrar."
        )

        return

    columnas = st.columns(2)

    for indice, farmacia in enumerate(farmacias):

        with columnas[indice % 2]:

            with st.container(
                border=True
            ):

                st.markdown(
                    f"### {farmacia['nombre']}"
                )

                st.write(
                    f"**Dirección:** "
                    f"{farmacia['direccion']}"
                )

                st.write(
                    f"**Localidad:** "
                    f"{farmacia['localidad']}"
                )

                st.write(
                    f"**Teléfono:** "
                    f"{farmacia['telefono']}"
                )

                st.write(
                    f"**Horario:** "
                    f"{farmacia['horario']}"
                )


# =========================================================
# ENCABEZADO / NAVEGACIÓN
# =========================================================

mostrar_html("""
    <div class="site-header">

        <div class="site-brand">

            <div class="brand-name">
                FarmaIA
            </div>

            <div class="brand-tag">
                Información educativa con Inteligencia Artificial
            </div>

        </div>


        <div class="site-nav">

            <a href="#consulta">
                Consultá
            </a>

            <a href="#informacion">
                Información
            </a>

            <a href="#funcionamiento">
                Cómo funciona
            </a>

        </div>

    </div>
""")


# =========================================================
# HERO PRINCIPAL
# =========================================================

mostrar_html("""
    <section class="hero-section">

        <div class="breadcrumb">
            Inicio
            <span>›</span>
            FarmaIA
        </div>


        <div class="hero-badge">
            ASISTENTE EDUCATIVO CON IA
        </div>


        <h1>
            Información inteligente sobre
            <span>medicamentos y síntomas</span>
        </h1>


        <p class="hero-description">

            Consultá información general de manera clara,
            ordenada y responsable.

            FarmaIA utiliza Inteligencia Artificial y técnicas
            de Prompt Engineering para generar respuestas
            estructuradas y fáciles de comprender.

        </p>


        <div class="hero-actions">

            <a
                class="button-primary"
                href="#consulta"
            >
                Comenzar consulta
            </a>


            <a
                class="button-secondary"
                href="#funcionamiento"
            >
                Cómo funciona
            </a>

        </div>


        <div class="hero-note">

            <strong>
                Información educativa.
            </strong>

            FarmaIA no realiza diagnósticos,
            no prescribe tratamientos y no reemplaza
            la consulta con profesionales de la salud.

        </div>

    </section>
""")


# =========================================================
# ANCLA CONSULTA
# =========================================================

mostrar_html("""
    <div id="consulta"></div>
""")


# =========================================================
# ENCABEZADO DE CONSULTA
# =========================================================

mostrar_html("""
    <div class="section-heading section-heading-main">

        <span class="section-eyebrow">
            CONSULTÁ
        </span>

        <h2>
            ¿Qué querés consultar hoy?
        </h2>

        <p>
            Seleccioná el tipo de consulta,
            completá la información y recibí una respuesta
            organizada por FarmaIA.
        </p>

    </div>
""")


# =========================================================
# CONTENEDOR PRINCIPAL DE CONSULTA
# =========================================================

with st.container(
    border=True
):

    tipo_consulta = st.radio(
        "Tipo de consulta",
        options=[
            "Medicamento",
            "Síntoma"
        ],
        horizontal=True,
        label_visibility="collapsed"
    )


    mostrar_html("""
        <div class="form-divider"></div>
    """)


    # =====================================================
    # MEDICAMENTO
    # =====================================================

    if tipo_consulta == "Medicamento":

        mostrar_html("""
            <div class="form-intro">

                <span class="form-label">
                    MEDICAMENTO
                </span>

                <h3>
                    Consulta por medicamento
                </h3>

                <p>
                    Obtené información general sobre su uso,
                    condición de venta, precauciones y
                    efectos adversos frecuentes.
                </p>

            </div>
        """)


        consulta = st.text_input(
            "Ingresá el nombre de un medicamento",
            placeholder="Ejemplo: Ibuprofeno"
        )


        with st.expander(
            "Ver ejemplos"
        ):

            st.write(
                "Ibuprofeno · Paracetamol · Amoxicilina"
            )


        boton = st.button(
            "Consultar medicamento",
            type="primary",
            use_container_width=True
        )


        if boton:

            (
                es_valida,
                mensaje_error,
                consulta_limpia
            ) = validar_medicamento(
                consulta
            )


            if not es_valida:

                st.warning(
                    mensaje_error
                )


            else:

                try:

                    with st.spinner(
                        "FarmaIA está analizando tu consulta..."
                    ):

                        respuesta = consultar_medicamento(
                            consulta_limpia
                        )


                    mostrar_html("""
                        <div class="status-message">
                            Consulta realizada correctamente.
                        </div>
                    """)


                    mostrar_html("""
                        <div class="result-title">

                            <span>
                                RESULTADO
                            </span>

                            <h2>
                                Respuesta de FarmaIA
                            </h2>

                        </div>
                    """)


                    with st.container(
                        border=True
                    ):

                        st.markdown(
                            respuesta
                        )


                    mostrar_farmacias()


                except Exception as error:

                    mostrar_error_consulta(
                        error,
                        "medicamento"
                    )


    # =====================================================
    # SÍNTOMA
    # =====================================================

    else:

        mostrar_html("""
            <div class="form-intro">

                <span class="form-label">
                    SÍNTOMA
                </span>

                <h3>
                    Consulta por síntoma
                </h3>

                <p>
                    Recibí orientación general,
                    medidas básicas y señales de alarma
                    para saber cuándo conviene consultar
                    a un profesional.
                </p>

            </div>
        """)


        consulta = st.text_area(
            "Describí brevemente el síntoma",
            placeholder=(
                "Ejemplo: Tengo dolor de garganta desde ayer"
            ),
            height=150
        )


        with st.expander(
            "Ver ejemplos"
        ):

            st.write(
                "Dolor de garganta desde ayer · "
                "Dolor de cabeza frecuente · "
                "Fiebre y malestar general"
            )


        boton = st.button(
            "Consultar síntoma",
            type="primary",
            use_container_width=True
        )


        if boton:

            (
                es_valida,
                mensaje_error,
                consulta_limpia
            ) = validar_sintoma(
                consulta
            )


            if not es_valida:

                st.warning(
                    mensaje_error
                )


            else:

                try:

                    with st.spinner(
                        "FarmaIA está analizando tu consulta..."
                    ):

                        respuesta = consultar_sintoma(
                            consulta_limpia
                        )


                    mostrar_html("""
                        <div class="status-message">
                            Consulta realizada correctamente.
                        </div>
                    """)


                    mostrar_html("""
                        <div class="result-title">

                            <span>
                                RESULTADO
                            </span>

                            <h2>
                                Respuesta de FarmaIA
                            </h2>

                        </div>
                    """)


                    with st.container(
                        border=True
                    ):

                        st.markdown(
                            respuesta
                        )


                except Exception as error:

                    mostrar_error_consulta(
                        error,
                        "síntoma"
                    )


# =========================================================
# INFORMACIÓN DE INTERÉS
# =========================================================

mostrar_html("""
    <div id="informacion"></div>
""")


mostrar_html("""
    <div class="section-heading">

        <span class="section-eyebrow">
            INFORMACIÓN DE INTERÉS
        </span>

        <h2>
            Una herramienta diseñada para orientar
        </h2>

        <p>
            FarmaIA combina Inteligencia Artificial,
            validaciones y prompts estructurados para
            brindar una experiencia clara y responsable.
        </p>

    </div>
""")


mostrar_html("""
    <div class="info-grid">

        <article class="info-card">

            <div class="card-number">
                01
            </div>

            <h3>
                Información clara
            </h3>

            <p>
                Las respuestas utilizan una estructura
                previamente definida para facilitar
                la lectura y comprensión.
            </p>

        </article>


        <article class="info-card">

            <div class="card-number">
                02
            </div>

            <h3>
                Uso responsable
            </h3>

            <p>
                FarmaIA evita diagnósticos,
                dosis y tratamientos personalizados
                mediante restricciones definidas
                en los prompts.
            </p>

        </article>


        <article class="info-card">

            <div class="card-number">
                03
            </div>

            <h3>
                Consulta guiada
            </h3>

            <p>
                La aplicación valida los datos antes
                de enviarlos al modelo y orienta al usuario
                durante todo el proceso.
            </p>

        </article>

    </div>
""")


# =========================================================
# FUNCIONAMIENTO
# =========================================================

mostrar_html("""
    <div id="funcionamiento"></div>
""")


mostrar_html("""
    <div class="section-heading">

        <span class="section-eyebrow">
            CÓMO FUNCIONA
        </span>

        <h2>
            De tu consulta a una respuesta organizada
        </h2>

        <p>
            El funcionamiento de FarmaIA se divide
            en cuatro pasos simples.
        </p>

    </div>
""")


mostrar_html("""
    <div class="steps-grid">

        <article class="step-card">

            <span>
                1
            </span>

            <h3>
                Elegí tu consulta
            </h3>

            <p>
                Seleccioná medicamento o síntoma.
            </p>

        </article>


        <article class="step-card">

            <span>
                2
            </span>

            <h3>
                Ingresá la información
            </h3>

            <p>
                Escribí el medicamento
                o describí brevemente el síntoma.
            </p>

        </article>


        <article class="step-card">

            <span>
                3
            </span>

            <h3>
                FarmaIA procesa la consulta
            </h3>

            <p>
                La entrada se valida y se integra
                con un prompt diseñado específicamente
                para la tarea.
            </p>

        </article>


        <article class="step-card">

            <span>
                4
            </span>

            <h3>
                Recibí la respuesta
            </h3>

            <p>
                La Inteligencia Artificial genera
                una respuesta utilizando
                una estructura previamente definida.
            </p>

        </article>

    </div>
""")


# =========================================================
# AVISO IMPORTANTE
# =========================================================

mostrar_html("""
    <div class="notice-box">

        <div class="notice-title">
            Aviso importante
        </div>

        <p>
            FarmaIA brinda información general
            con fines exclusivamente educativos.

            No realiza diagnósticos médicos,
            no prescribe medicamentos ni tratamientos
            personalizados y no sustituye la evaluación
            de médicos o farmacéuticos.
        </p>

    </div>
""")


# =========================================================
# FOOTER PERSONALIZADO
# =========================================================

mostrar_html("""
    <div class="site-footer">

        <div class="footer-main">

            <strong>
                FarmaIA
            </strong>

        <p>
             Proyecto Final · Prompt Engineering para Programadores · Coderhouse
        </p>

        </div>

        <div class="footer-note">

            Proyecto académico independiente.
            No pertenece ni representa a organismos
            oficiales de salud.

        </div>

    </div>
""")