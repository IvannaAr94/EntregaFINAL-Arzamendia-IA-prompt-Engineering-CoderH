import os

from dotenv import load_dotenv
from groq import Groq

from utils.prompts import (
    PROMPT_SISTEMA_MEDICAMENTO,
    PROMPT_SISTEMA_SINTOMA,
    crear_prompt_medicamento,
    crear_prompt_sintoma,
)


# ============================================================
# CONFIGURACIÓN DE VARIABLES DE ENTORNO
# ============================================================

# Cargamos las variables almacenadas en el archivo .env.
# De esta manera evitamos escribir la API Key directamente
# dentro del código fuente.
load_dotenv()


# ============================================================
# CONFIGURACIÓN DEL MODELO
# ============================================================

# Utilizamos un modelo de producción disponible actualmente
# en Groq Cloud.
MODELO_IA = "openai/gpt-oss-20b"

# ============================================================
# CLIENTE DE GROQ
# ============================================================

def obtener_cliente_groq():
    """
    Crea y devuelve una instancia del cliente de Groq.

    La API Key se obtiene desde la variable de entorno
    GROQ_API_KEY.

    Returns:
        Groq: cliente configurado para realizar consultas.

    Raises:
        ValueError: si la API Key no está configurada.
    """

    # Obtenemos la API Key desde las variables de entorno.
    api_key = os.getenv("GROQ_API_KEY")

    # Verificamos que exista.
    if not api_key:
        raise ValueError(
            "No se encontró la variable GROQ_API_KEY. "
            "Verificá la configuración del archivo .env."
        )

    # Eliminamos posibles espacios accidentales.
    # Esto evita errores en el encabezado de autenticación.
    api_key = api_key.strip()

    # Creamos y devolvemos el cliente.
    return Groq(api_key=api_key)


# ============================================================
# FUNCIÓN GENERAL PARA CONSULTAR A LA IA
# ============================================================

def generar_respuesta(prompt_sistema, prompt_usuario):
    """
    Envía una consulta al modelo utilizando dos roles:

    - system: contiene las reglas permanentes de FarmaIA.
    - user: contiene únicamente la consulta del usuario.

    Args:
        prompt_sistema (str): reglas e instrucciones de FarmaIA.
        prompt_usuario (str): consulta realizada por el usuario.

    Returns:
        str: respuesta generada por el modelo.
    """

    # Creamos el cliente de Groq.
    cliente = obtener_cliente_groq()

    # Enviamos la solicitud al modelo.
    respuesta = cliente.chat.completions.create(

        # Modelo de lenguaje utilizado por FarmaIA.
        model=MODELO_IA,

        # Separamos las instrucciones permanentes
        # de la consulta real del usuario.
        messages=[
            {
                "role": "system",
                "content": prompt_sistema
            },
            {
                "role": "user",
                "content": prompt_usuario
            }
        ],

        # Una temperatura baja genera respuestas
        # más consistentes y menos creativas.
        temperature=0.3,

        # Limitamos la extensión máxima de la respuesta.
        # También ayuda a controlar el consumo de tokens.
        max_tokens=800
    )

    # Extraemos únicamente el texto generado por la IA.
    contenido = respuesta.choices[0].message.content

    # Comprobamos que la respuesta no venga vacía.
    if not contenido:
        raise ValueError(
            "La IA no devolvió una respuesta válida."
        )

    # Eliminamos espacios innecesarios y devolvemos el resultado.
    return contenido.strip()


# ============================================================
# CONSULTA DE MEDICAMENTOS
# ============================================================

def consultar_medicamento(medicamento):
    """
    Consulta información general sobre un medicamento.

    Args:
        medicamento (str): medicamento ingresado por el usuario.

    Returns:
        str: respuesta estructurada generada por FarmaIA.
    """

    # Creamos el mensaje correspondiente al medicamento.
    prompt_usuario = crear_prompt_medicamento(medicamento)

    # Utilizamos el prompt de sistema específico
    # para consultas farmacológicas.
    return generar_respuesta(
        PROMPT_SISTEMA_MEDICAMENTO,
        prompt_usuario
    )


# ============================================================
# CONSULTA DE SÍNTOMAS

def consultar_sintoma(sintoma):
    """
    Brinda información educativa general sobre un síntoma.

    Args:
        sintoma (str): síntoma ingresado por el usuario.

    Returns:
        str: respuesta estructurada generada por FarmaIA.
    """

    # Creamos el mensaje correspondiente al síntoma.
    prompt_usuario = crear_prompt_sintoma(sintoma)

    # Utilizamos el prompt de sistema específico
    # para consultas relacionadas con síntomas.
    return generar_respuesta(
        PROMPT_SISTEMA_SINTOMA,
        prompt_usuario
    )