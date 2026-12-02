# # Publicidad contextual basada en PLN

Práctica 1 — Marketing

Este proyecto desarrolla un sistema de publicidad contextual basado en PLN que analiza el contenido textual de una página web para asignarle una categoría temática y generar un anuncio relacionado, sin utilizar datos personales ni historial de navegación del usuario.

El proyecto ha evolucionado en tres etapas:

- **Hito 1:** comprobamos si los textos contenían suficiente señal temática para distinguir contextos usando preprocesamiento y TF-IDF.
- **Hito 2:** añadimos WikiHow, incorporamos un modelo generativo para asignar categorías y generar anuncios, y evaluamos los resultados con dos anotadores humanos.
- **Hito final:** ampliamos el corpus con Reddit, Forocoches y blogs, comparamos el modelo generativo con un modelo base clásico, añadimos matrices de confusión, métricas por fuente y análisis estadístico.

La pregunta de marketing que guía el proyecto es:

**¿Podemos mostrar publicidad relevante según el contenido de una página web, sin necesidad de utilizar información personal del usuario?**

## Corpus
## Corpus

El corpus final contiene **3.406 documentos en español** procedentes de cinco tipos de fuente:

| Fuente | Documentos |
|---|---:|
| Noticias | 2.048 |
| WikiHow | 500 |
| Reddit | 258 |
| Forocoches | 300 |
| Blogs | 300 |
| **Total** | **3.406** |

La unidad de análisis es el documento completo.

La ampliación del corpus permite comprobar si el sistema generaliza más allá del dominio periodístico y se acerca mejor a la variedad de páginas que existiría en un entorno real de publicidad contextual.
- **Dataset:** [`mteb/SpanishNewsClassification`](https://huggingface.co/datasets/mteb/SpanishNewsClassification) (Hugging Face)
- **Volumen:** 2.048 documentos en español
- **Unidad de análisis:** documento completo
- **Categorías:** 12, con una distribución prácticamente equilibrada (~170 documentos por categoría)

El corpus conserva las categorías como etiquetas numéricas sin su nombre. Para
recuperarlas se cruzaron los textos con el dataset fuente
[`mteb/spanish_news`](https://huggingface.co/datasets/mteb/spanish_news),
obteniendo el siguiente mapeo:

| Label | Categoría | Label | Categoría |
|---|---|---|---|
| 0 | alimentation | 6 | motor |
| 1 | astronomy | 7 | play |
| 2 | economy | 8 | politics |
| 3 | fashion | 9 | religion |
| 4 | medicine | 10 | sport |
| 5 | military | 11 | tech |

## Estructura del repositorio

```
.
├── data/
│   ├── raw/          # Corpus original (train-00000-of-00001.parquet)
│   ├── processed/    # Datos derivados (SpanishNewsClassification.xlsx)
│   ├── sample/       # Muestra de 20 documentos para inspección rápida
│   └── hito2/        # Corpus ampliado, muestras, respuestas, anotaciones y resultados
│       └── fuentes/  # Textos de Reddit, foros y blogs (scripts/descargar_fuentes.py)
├── figures/          # Matrices de confusión y gráficos de 03_ampliacion.ipynb
├── notebooks/
│   ├── 01_hito1.ipynb       # EDA, preprocesamiento y análisis TF-IDF
│   ├── 02_hito2.ipynb       # Generación de anuncios con IA y evaluación humana
│   ├── 03_ampliacion.ipynb  # Más fuentes, dataset ampliado, matrices de confusión y comparativas
│   └── contexto.py          # Prompt y extracción de campos compartidos
├── scripts/
│   └── descargar_fuentes.py # Descarga y limpieza de Reddit, foros y blogs
├── bitacora.md       # Registro cronológico de decisiones del proyecto
├── requirements.txt  # Dependencias con versiones fijadas
└── README.md
```

## Instalación

Requiere Python 3.11 o superior.

```bash
git clone https://github.com/jaimemm815/p1n-marketing-martinezfabani.git
cd p1n-marketing-martinezfabani

python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux

pip install -r requirements.txt
```

El modelo de spaCy para español (`es_core_news_sm`) se instala junto con el
resto de dependencias desde `requirements.txt`. Si fuese necesario instalarlo
por separado:

```bash
python -m spacy download es_core_news_sm
```

## Ejecución

```bash
jupyter lab
```

Abrir `notebooks/01_hito1.ipynb` y ejecutar las celdas en orden. El notebook lee
el corpus desde `data/raw/` mediante rutas relativas, por lo que no requiere
configuración adicional.

Los notebooks `02_hito2.ipynb` y `03_ampliacion.ipynb` funcionan sin API key
(modo `manual`, con las respuestas ya generadas en `data/hito2/`). Para volver
a descargar las fuentes de Reddit, foros y blogs:

```bash
python scripts/descargar_fuentes.py
```

## Fuentes del corpus ampliado

| Fuente | Dataset (Hugging Face) | Documentos |
|---|---|---|
| Noticias | `mteb/SpanishNewsClassification` | 2.048 |
| WikiHow | artículos de es.wikihow.com | 500 |
| Reddit | `Maverz/reddit-hispano-mundial-2026` | 258 |
| Foros | `mateo-19182/forocoches-threads-v3` | 300 |
| Blogs | `HuggingFaceFW/fineweb-2` (`spa_Latn`, dominios de blog) | 300 |

Los resultados de la ampliación (matriz de confusión frente a la categoría
real, comparativa con un clasificador TF-IDF y comparativa entre fuentes) se
resumen en `bitacora.md`.

## Metodología

### 1. Análisis exploratorio

Revisión de dimensiones, tipos, valores nulos, textos vacíos y duplicados;
distribución de categorías; y análisis de la longitud de los documentos por
categoría.

### 2. Preprocesamiento

El pipeline (`preprocess_text`) se aplica en este orden:

1. **Tokenización** con spaCy (`es_core_news_sm`), que separa correctamente las
   unidades léxicas del español.
2. **Conversión a minúsculas**, para evitar que una misma palabra se trate como
   términos distintos.
3. **Eliminación de stopwords**, conservando las negaciones `no`, `nunca`,
   `jamás` y `sin` por su relevancia para análisis posteriores de tono.
4. **Lematización**, preferida al stemming por mantener formas
   lingüísticamente interpretables.
5. **Eliminación de puntuación y espacios**. Las cifras se conservan, ya que
   aportan información en categorías como economía, deporte o medicina.

### 3. Vectorización

Representación TF-IDF (`TfidfVectorizer`, `min_df=3`) sobre el texto procesado,
y extracción de los términos más característicos de cada categoría a partir del
TF-IDF medio.

## Resultados principales

**Impacto del preprocesamiento**

| Métrica | Antes | Después | Reducción |
|---|---|---|---|
| Tokens totales | 1.396.903 | 689.489 | −50,6 % |
| Tamaño del vocabulario | 136.252 | 66.091 | −51,5 % |

**Longitud de los documentos**

La distribución presenta una cola derecha pronunciada: percentil 90 en 1.215
palabras, percentil 95 en 1.559 y percentil 99 en 2.769. Solo 3 documentos
superan las 5.000 palabras; el más extremo pertenece a `medicine` con 29.746.

**Separabilidad léxica**

La comparación de los 15 términos con mayor TF-IDF de `sport` y `tech` muestra
un solapamiento de solo el 13,3 % (2 de 15 términos, `no` y `él`). En `sport`
dominan términos de competición (`partido`, `equipo`, `jugador`, `gol`), y en
`tech` términos de producto y servicio (`dispositivo`, `apple`, `usuario`,
`google`). Esta diferenciación es una primera señal favorable para la
clasificación temática automática.

## Limitaciones

- **Sesgo de fuente:** el corpus es periodístico, por lo que los resultados
  pueden no generalizar a blogs, tiendas online, foros o páginas corporativas,
  que son destinos habituales de la publicidad contextual.
- **Distribución artificial:** las categorías están prácticamente balanceadas,
  lo que resulta útil para el modelado pero no refleja la distribución real de
  contenidos en la web.
- **Calidad del texto:** se detectan términos residuales en inglés (`the`,
  `of`) y tokens anómalos (`|`), indicio de documentos no normalizados.
- **Granularidad:** las 12 categorías son amplias; la publicidad contextual
  real suele requerir una taxonomía más fina.


#### Resultados finales

En las 50 noticias de la muestra de evaluación, donde existe una categoría real del dataset, se compararon dos sistemas:

| Sistema | Exactitud | F1 macro |
|---|---:|---:|
| Modelo generativo Claude | 82 % | 0,79 |
| TF-IDF + Regresión Logística | 92 % | 0,92 |

El clasificador clásico obtiene mejores resultados dentro del dominio periodístico, aunque la diferencia entre ambos sistemas no resulta estadísticamente significativa con la muestra de 50 noticias (McNemar, p = 0,125).

Fuera del dominio de noticias, la confianza del clasificador TF-IDF disminuye claramente y aumenta el desacuerdo con el modelo generativo. Esto indica que el cambio de tipo de página afecta al rendimiento y que una taxonomía diseñada para noticias no representa bien todos los contenidos de la web.

El principal aprendizaje del proyecto es que el problema no depende únicamente del modelo. También influyen:

- la calidad y amplitud de la taxonomía;
- el cambio de dominio entre fuentes;
- la calidad de la anotación humana;
- la disponibilidad de etiquetas reales para evaluar.

Como recomendación final, planteamos un sistema híbrido: utilizar un clasificador clásico cuando trabaja en un dominio conocido y tiene alta confianza, y recurrir a un modelo generativo cuando el contenido es más diverso o está fuera del dominio de entrenamiento.

Para medir impacto real de marketing sería necesario un experimento posterior, por ejemplo un A/B test con métricas como CTR o conversión.

## Autores

- Jaime Martínez Martínez
- Isabella Fabani

CUNEF Universidad · Curso 2026-2027