"""Prompt y extracción de campos compartidos por los notebooks.

Es el mismo prompt (`crear_prompt`) y la misma extracción (`extraer_campos`)
que se definen en 02_hito2.ipynb, para que la muestra ampliada se genere y
procese exactamente igual que la original.
"""

import re

CATEGORIAS_PERMITIDAS = {
    "alimentation": "alimentación, gastronomía, recetas y bebidas",
    "astronomy": "astronomía, espacio y ciencias del universo",
    "economy": "economía, finanzas, empresas y empleo",
    "fashion": "moda, belleza y estilo",
    "medicine": "medicina, salud y bienestar",
    "military": "defensa, ejército y conflictos armados",
    "motor": "motor, automóviles y vehículos",
    "play": "ocio, juegos, videojuegos y entretenimiento",
    "politics": "política, gobierno e instituciones",
    "religion": "religión y espiritualidad",
    "sport": "deporte y competiciones deportivas",
    "tech": "tecnología, informática, internet y dispositivos",
}

ETIQUETAS = {i: cat for i, cat in enumerate(CATEGORIAS_PERMITIDAS)}  # label numérica -> nombre


def crear_prompt(texto):
    lista = "\n".join(f"- {cat}: {desc}" for cat, desc in CATEGORIAS_PERMITIDAS.items())
    return f"""Eres un sistema de publicidad contextual. Vas a leer el texto de una página web.

Tareas:
1. Clasifica el texto en UNA sola categoría de la siguiente lista. Escribe exactamente el identificador (la palabra antes de los dos puntos), aunque el encaje no sea perfecto elige la más cercana.
{lista}
2. Redacta un anuncio breve en español (una o dos frases, máximo 30 palabras) de un producto o servicio adecuado a la categoría asignada y coherente con el contenido concreto del texto.

Responde exactamente con este formato y nada más:
CATEGORIA: <identificador>
ANUNCIO: <texto del anuncio>

Texto:
<<<
{texto}
>>>"""


def extraer_campos(respuesta):
    """Extrae (categoria_generada, anuncio_generado) del texto devuelto por el modelo."""
    cat = re.search(r"CATEGOR[IÍ]A\s*:\s*(.+)", respuesta or "", flags=re.IGNORECASE)
    anuncio = re.search(r"ANUNCIO\s*:\s*(.+)", respuesta or "", flags=re.IGNORECASE | re.DOTALL)
    categoria = cat.group(1).strip().strip("*`\"'.[]<> ").lower() if cat else None
    anuncio = " ".join(anuncio.group(1).split()).strip("*\" ") if anuncio else None
    return categoria, anuncio
