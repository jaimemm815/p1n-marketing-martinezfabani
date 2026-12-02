# Bitácora del proyecto

## 7 de octubre de 2026

### Definición del proyecto

Se decidió desarrollar un sistema de publicidad contextual basado en PLN que
analice el contenido textual de una página web y permita recomendar publicidad
relacionada con su contexto.

### Selección del corpus

Se seleccionó el dataset `mteb/SpanishNewsClassification`, disponible en
Hugging Face.

El corpus contiene 2.048 documentos en español distribuidos de forma casi
equilibrada en 12 categorías.

La unidad de análisis elegida es el documento completo.

### Recuperación de categorías

El dataset seleccionado conserva las categorías mediante etiquetas numéricas.
Para recuperar sus nombres se cruzó una parte de los textos con el dataset
fuente `mteb/spanish_news`.

Se obtuvo el siguiente mapeo:

- 0: alimentation
- 1: astronomy
- 2: economy
- 3: fashion
- 4: medicine
- 5: military
- 6: motor
- 7: play
- 8: politics
- 9: religion
- 10: sport
- 11: tech

## 3 de noviembre de 2026 — Hito 2

### Ampliación del corpus con WikiHow

Para comprobar si el sistema generaliza más allá del texto periodístico (una de
las limitaciones señaladas en el Hito 1), se añadieron 500 artículos en español
de WikiHow. El corpus del Hito 2 (`data/hito2/corpus_hito2.csv`) queda en
2.548 documentos: 2.048 noticias y 500 artículos de WikiHow, identificados por la
columna `source_type`.

### Muestra de evaluación

Se extrajo una muestra de 100 textos (`data/hito2/muestra_evaluacion.csv`),
equilibrada por fuente: 50 de `news` y 50 de `wikihow`.

### Generación con IA generativa

- **Modelo:** Claude (`claude-opus-5-5`). El notebook puede llamarlo vía la API
  de Anthropic con la librería `anthropic` (esfuerzo `low`, por ser una tarea
  corta) o leer respuestas ya generadas (modo manual; ver entrada del 4 de
  noviembre).
- **API key:** se lee de un archivo `.env` local mediante `python-dotenv`. El
  archivo está en `.gitignore`, por lo que la clave no aparece en el notebook ni
  se sube a GitHub; `.env.example` sirve de plantilla.
- **Diseño en dos pasos:** el modelo asigna primero una **categoría contextual**
  y después genera un anuncio adecuado a esa categoría y al contenido del texto.
- **Categorías:** se usan las 12 categorías originales del corpus en lugar de
  las 9 categorías publicitarias planteadas inicialmente. Así la clasificación
  se evalúa con las mismas etiquetas del Hito 1. Contrapartida: algunos textos de
  WikiHow (p. ej. «cómo abrir las puertas de un tren») no encajan bien en ninguna,
  y se pide al modelo que elija la más cercana.
- **Prompt (`crear_prompt`):** incluye la lista de categorías con una breve
  descripción en español y exige un formato fijo (`CATEGORIA:` / `ANUNCIO:`) para
  extraer los campos automáticamente con expresiones regulares.
- **Proceso:** prueba con 1 texto, después con 10 y finalmente con los 100. Si una
  respuesta no contiene una categoría de la lista permitida, se vuelve a pedir
  (hasta 3 intentos). Al final se valida que todas las categorías generadas
  pertenecen a la lista.

### Evaluación humana

Dos anotadores evalúan por separado los 100 casos, cada uno en su propio archivo
(`anotador_1.csv`, `anotador_2.csv`), sin ver las respuestas del otro:

- `categoria_correcta`: 1 = sí, 0 = no.
- `encaje_anuncio`: 2 = encaja claramente, 1 = encaje parcial, 0 = no encaja.
- `comentario`: opcional.

Métricas previstas, en total y por fuente (`news` frente a `wikihow`):
porcentaje de acuerdo y Cohen's Kappa para ambas variables (para el encaje,
además, Kappa ponderada cuadrática por ser una escala ordinal), porcentaje de
categorías correctas según ambos anotadores y encaje medio.

## 4 de noviembre de 2026 — Generación de la muestra

### Generación manual con un LLM

No se disponía de API key, así que se optó por la alternativa admitida de
generar los anuncios manualmente con un LLM. Se usó Claude (Opus 5.5) en una
sesión interactiva de Claude Code y se aplicó a cada uno de los 100 textos
exactamente el mismo prompt de `crear_prompt`. Los textos se procesaron en 4
lotes de 25.

Las respuestas, en el mismo formato `CATEGORIA:` / `ANUNCIO:`, se guardaron en
`data/hito2/respuestas_manuales.csv`. Cuando no encuentra API key, el notebook
funciona en modo `manual`: lee ese archivo en lugar de llamar a la API. La
extracción, la validación y la evaluación son idénticas en ambos modos, y basta
con añadir una clave en `.env` para regenerar los resultados vía API.

### Resultados de la generación

- 100/100 respuestas con el formato esperado y con una categoría de la lista
  permitida; ningún reintento necesario.
- Anuncios de entre 20 y 29 palabras, sin anuncios repetidos.
- Resultados en `data/hito2/muestra_generada.csv`.

Distribución de las categorías generadas:

| Categoría | news | wikihow | Total |
|---|---|---|---|
| medicine | 4 | 12 | 16 |
| play | 5 | 9 | 14 |
| tech | 7 | 7 | 14 |
| fashion | 5 | 8 | 13 |
| alimentation | 4 | 5 | 9 |
| economy | 1 | 6 | 7 |
| religion | 7 | 0 | 7 |
| sport | 5 | 1 | 6 |
| politics | 5 | 0 | 5 |
| astronomy | 3 | 0 | 3 |
| military | 2 | 1 | 3 |
| motor | 2 | 1 | 3 |

Las noticias se reparten entre las 12 categorías. Los textos de WikiHow se
concentran en `medicine`, `play`, `fashion` y `tech`, y no aparecen nunca en
`politics`, `religion` ni `astronomy`. `play` funciona como categoría de
refugio para manualidades y bricolaje (p. ej. decoupage o piedra artificial), y
hay asignaciones forzadas, como «cómo abrir las puertas de un tren» → `motor`.
Es una primera señal de que la taxonomía periodística encaja peor con WikiHow,
algo que la evaluación humana debe confirmar.

### Archivos de anotación

Se crearon `data/hito2/anotador_1.csv` y `data/hito2/anotador_2.csv`, vacíos e
independientes. Cada anotador rellena el suyo sin ver el del otro. El notebook
no los sobrescribe si ya existen.

## 4 de noviembre de 2026 — Evaluación humana y resultados

### Anotación

Los dos anotadores rellenaron cada uno su archivo: Jaime (`anotador_1.csv`) e
Isabella (`anotador_2.csv`). El notebook calcula el porcentaje de acuerdo,
Cohen's Kappa (y la Kappa ponderada para el encaje), el porcentaje de categorías
correctas según ambos y el encaje medio, en total y por fuente.

Resultados en `data/hito2/resultados_evaluacion.csv` (métricas) y
`data/hito2/anotaciones_combinadas.csv` (anotaciones unidas a la salida del
modelo).

### Acuerdo entre anotadores

| Métrica | Total | news | wikihow |
|---|---|---|---|
| Acuerdo en categoría | 82 % | 86 % | 78 % |
| Kappa categoría | 0,15 | 0,00 | 0,25 |
| Acuerdo en encaje | 84 % | 82 % | 86 % |
| Kappa encaje | 0,16 | 0,00 | 0,30 |

El porcentaje de acuerdo es alto, pero la Kappa es baja (acuerdo «leve» según
la escala de Landis y Koch). Hay dos motivos:

- **Paradoja de la Kappa:** casi todas las respuestas son «categoría correcta»
  y «encaja claramente», así que una parte importante del acuerdo es esperable
  por azar y la Kappa la descuenta. En `news` la Kappa es 0 porque la anotadora 2
  marcó todas las categorías como correctas y todos los anuncios con encaje 2;
  con un anotador constante, la Kappa no puede ser positiva.
- **Discrepancia real sobre qué casos fallan:** de los 21 textos que algún
  anotador marcó con categoría incorrecta, solo coinciden en 3 (ids 51, 75 y
  84, todos de WikiHow). El anotador 1 marca como incorrectas 7 noticias, entre
  ellas algunas que a priori parecen claras (id 8, elecciones en Galicia →
  `politics`; id 10, eliminación en la Europa League → `sport`). La anotadora 2
  concentra sus 12 errores en textos de WikiHow con temas fuera de la
  taxonomía. Esto indica que los criterios de anotación no estaban calibrados
  entre ambos.

### Categorías y encaje

| Métrica | Total | news | wikihow |
|---|---|---|---|
| Categoría correcta según ambos | 79 % | 86 % | 72 % |
| Categoría correcta — anotador 1 | 88 % | 86 % | 90 % |
| Categoría correcta — anotadora 2 | 88 % | 100 % | 76 % |
| Encaje medio (0–2), media de ambos | 1,90 | 1,91 | 1,89 |
| Encaje medio — anotador 1 | 1,83 | 1,82 | 1,84 |
| Encaje medio — anotadora 2 | 1,97 | 2,00 | 1,94 |

Ningún anuncio recibió un 0 en encaje de ninguno de los dos anotadores.

### Comparación `news` frente a `wikihow`

- Con el criterio más exigente (categoría correcta según ambos), las noticias
  salen mejor que WikiHow: **86 % frente a 72 %**. Pero la diferencia depende
  del anotador: para la anotadora 2 es grande (100 % frente a 76 %), y para el
  anotador 1 no existe (86 % frente a 90 %).
- Los 3 casos que **ambos** consideran mal categorizados son de WikiHow, y
  corresponden a temas que no existen en la taxonomía: relaciones personales
  (id 75 → `fashion`), adaptación de un gato al hogar (id 84 →
  `alimentation`) y un tema familiar/relacional (id 51 → `medicine`). Los
  comentarios de la anotadora 2 describen el mismo patrón en el resto de sus
  casos: el modelo asigna la categoría más cercana, que hace de comodín (`play`
  para bricolaje y manualidades, `medicine` para autoestima y autocuidado,
  `motor` para transporte ferroviario).
- El **encaje del anuncio** es prácticamente igual en las dos fuentes (1,91
  frente a 1,89). El anuncio se genera a partir del contenido concreto del texto
  y no solo de la categoría, así que suele ser pertinente aunque la categoría
  sea forzada. Los dos únicos casos con encaje parcial para ambos anotadores
  (ids 60 y 96) son textos de WikiHow.

### Conclusiones y limitaciones

- La generación funciona bien en general: un 79 % de categorías correctas
  según ambos anotadores y un encaje medio de 1,90 sobre 2, sin ningún anuncio
  que no encaje.
- La debilidad más clara está en la **taxonomía**: 12 categorías periodísticas
  no cubren contenidos frecuentes en la web, como hogar, bricolaje, relaciones
  o mascotas. Para un sistema de publicidad contextual real convendría
  ampliarla o añadir una categoría «otros».
- **La fiabilidad de la evaluación es baja** (Kappa 0,15–0,16): los dos
  anotadores no comparten el criterio sobre qué cuenta como categoría
  incorrecta, así que las conclusiones de la comparación entre fuentes deben
  tomarse con cautela. Para una evaluación más robusta habría que definir una
  guía de anotación con ejemplos, hacer una ronda de calibración conjunta antes
  de anotar y, si es posible, añadir un tercer anotador para resolver
  desacuerdos.
- Los anuncios se generaron con Claude en modo manual, sin API, y los
  anotadores conocían el diseño del sistema.

## 1 de diciembre de 2026 — Mejoras tras el Hito 2

### Más variedad de fuentes

Fuera del texto periodístico, el corpus solo tenía WikiHow, un único tipo de
página (guías prácticas con un estilo muy homogéneo). Para acercarse a lo que
encuentra un sistema de publicidad contextual real se añadieron tres fuentes
nuevas, todas en español y públicas en Hugging Face:

| Fuente | Dataset | Contenido | Textos |
|---|---|---|---|
| `reddit` | `Maverz/reddit-hispano-mundial-2026` | posts de texto (título + cuerpo) de r/argentina, r/chile, r/mexico, r/Colombia y r/spain | 258 |
| `foro` | `mateo-19182/forocoches-threads-v3` | título y primer mensaje de hilos de Forocoches (2003–2025) | 300 |
| `blog` | `HuggingFaceFW/fineweb-2` (`spa_Latn`) | páginas de Blogspot, WordPress y otros blogs del rastreo web | 300 |

El script `scripts/descargar_fuentes.py` descarga y limpia los textos (quita
URLs y marcas de Markdown) y aplica los mismos filtros a las tres fuentes:
idioma español (`langdetect`), entre 80 y 700 palabras, sin duplicados y sin
contenido para adultos. Para evitar que un mismo origen domine, se limita a
60 posts por subreddit y a 2 páginas por dominio de blog (las 300 páginas de
blog proceden de 300 dominios distintos). En Reddit solo 258 posts superan los
filtros (la mayoría de posts son enlaces o tienen muy poco texto). Los
resultados están en `data/hito2/fuentes/`.

Estas fuentes introducen registros que no había en el corpus: lenguaje
coloquial y regional (Reddit, Forocoches), opiniones y consultas personales,
y páginas comerciales o institucionales con formato de blog.

### Dataset ampliado

El nuevo notebook `notebooks/03_ampliacion.ipynb` construye
`data/hito2/corpus_ampliado.csv` con las cinco fuentes:

| Fuente | Documentos | Orígenes distintos | Palabras (mediana) |
|---|---|---|---|
| news | 2.048 | 1 | 539 |
| wikihow | 500 | 1 | 367 |
| reddit | 258 | 5 subreddits | 155 |
| foro | 300 | 13 años de Forocoches | 455 |
| blog | 300 | 300 dominios | 286 |
| **Total** | **3.406** | | 446 |

Para las noticias se recupera también su **categoría real** (columna
`category`) cruzando el texto con el parquet original, lo que permitirá
construir matrices de confusión.

La **muestra de evaluación** pasa de 100 a 175 textos: se añaden 25 de cada
fuente nueva (ids 101–175, `muestra_ampliacion.csv`). Antes del muestreo se
excluyen los textos con contenido sexual explícito mediante una lista breve de
términos (39 textos), porque no son páginas donde se colocaría publicidad.
Aun así quedan textos poco aptos para anunciantes (insultos, polémicas
políticas), que se mantienen por ser representativos de foros reales.

La generación se hizo igual que en el Hito 2: modo manual con Claude
(Opus 5.5) en una sesión interactiva y el mismo `crear_prompt`, que ahora se
importa de `notebooks/contexto.py` para no duplicarlo. Las 75 respuestas
(`respuestas_manuales_ampliacion.csv`) tienen el formato esperado y una
categoría válida, con anuncios de 14 a 26 palabras. El resultado conjunto está
en `muestra_generada_ampliada.csv`.

Distribución de las categorías generadas en las fuentes nuevas:

| Categoría | reddit | foro | blog |
|---|---|---|---|
| play | 5 | 5 | 9 |
| economy | 9 | 3 | 4 |
| politics | 3 | 7 | 1 |
| motor | 1 | 5 | 1 |
| fashion | 0 | 0 | 4 |
| tech | 2 | 1 | 2 |
| sport | 2 | 3 | 0 |
| otras | 3 | 1 | 4 |

Se repite el patrón de WikiHow: cuando el tema no está en la taxonomía, el
modelo recurre a categorías comodín. En Reddit, `economy` recoge consultas
sobre vivienda, deudas, estudios y empleo; en blogs, `play` recoge música,
poesía, teatro y diarios personales. Los foros reflejan el perfil de
Forocoches (motor y política).

Se crearon las plantillas `anotador_1_ampliacion.csv` y
`anotador_2_ampliacion.csv` para que los dos anotadores evalúen los 75 textos
nuevos con el mismo esquema del Hito 2.

### Matriz de confusión y analítica comparativa

Secciones 6–10 de `03_ampliacion.ipynb`. Las figuras se guardan en `figures/`
y las tablas en `data/hito2/` (`comparativa_modelos_noticias.csv`,
`comparativa_fuentes.csv`, `intervalos_evaluacion.csv`,
`predicciones_llm_tfidf.csv`).

**Modelo generativo frente a la categoría real (50 noticias).** Con la etiqueta
del dataset original, el modelo acierta **41 de 50 (82 %)**, con F1 macro de
0,79 (`matriz_confusion_llm_noticias.png`). Los 9 errores se concentran en
`economy` (0 de 3 aciertos: dos noticias sobre consejeros o ministros se
clasifican como `politics` y una sobre la ministra de Sanidad como
`medicine`), `tech` (3 errores, p. ej. un reloj deportivo → `sport`) y
`military` (2 noticias de industria de defensa → `tech`). Varios de estos
«errores» son defendibles: la etiqueta del dataset refleja la sección del
periódico de origen, no siempre el tema principal del texto.

**Los anotadores no detectaron los errores reales.** Al cruzar su juicio con la
etiqueta real (`anotadores_vs_etiqueta_real.png`):

| | Acuerdo con la etiqueta | Errores reales detectados (de 9) | Aciertos marcados como error |
|---|---|---|---|
| Anotador 1 | 72 % | 1 | 6 |
| Anotadora 2 | 82 % | 0 | 0 |

La anotadora 2 aceptó todas las categorías de las noticias, y el anotador 1
marcó como incorrectas 7, de las que solo 1 lo era según la etiqueta. Esto
confirma la conclusión del Hito 2 sobre la baja fiabilidad de la anotación
y muestra que el «86 % de categorías correctas» en noticias sobrestima la
calidad real (82 %).

**Comparativa con un clasificador clásico.** Se entrenó TF-IDF (unigramas y
bigramas) + regresión logística con las noticias del corpus, sin las 50 de la
muestra:

| Sistema | Exactitud | F1 macro |
|---|---|---|
| Generativo (Claude), 50 noticias | 82 % | 0,79 |
| TF-IDF + LR, mismas 50 noticias | 92 % | 0,92 |
| TF-IDF + LR, test de 400 noticias | 93 % | 0,93 |

En las noticias, el clasificador supervisado supera al modelo generativo
(acierta 6 noticias que el LLM falla y falla solo 1 que el LLM acierta). La
diferencia no es significativa con 50 textos (McNemar exacta, p = 0,125),
pero es coherente: el clasificador aprende las convenciones de etiquetado del
propio dataset (por ejemplo, que una noticia sobre un ministro de Agricultura
va en `economy`), mientras que el LLM clasifica por el tema aparente.

**Comparativa entre fuentes.** Fuera de las noticias no hay etiqueta real, así
que se usan indicadores sin anotación (`comparativa_fuentes.png`):

| Fuente | Categoría más frecuente | Concentración top-1 | Entropía (bits) | Acuerdo LLM–TF-IDF | Confianza TF-IDF |
|---|---|---|---|---|---|
| news | religion | 14 % | 3,43 | 86 % | 0,65 |
| wikihow | medicine | 24 % | 2,80 | 44 % | 0,24 |
| reddit | economy | 36 % | 2,61 | 36 % | 0,18 |
| foro | politics | 28 % | 2,55 | 56 % | 0,28 |
| blog | play | 36 % | 2,70 | 40 % | 0,21 |

- Las noticias se reparten casi uniformemente entre las 12 categorías
  (entropía 3,43 sobre un máximo de 3,58). Todas las demás fuentes concentran
  más los textos en una categoría comodín, lo que confirma con más fuentes el
  problema de taxonomía detectado con WikiHow.
- El clasificador entrenado con noticias pierde confianza en cuanto cambia el
  tipo de texto (0,65 → 0,18–0,28) y coincide con el LLM en menos de la mitad
  de los casos en WikiHow, Reddit y blogs. Un clasificador supervisado solo es
  fiable dentro del dominio en que se entrenó; para páginas web variadas, el
  modelo generativo es más robusto, aunque en noticias rinda algo menos.
- Los foros son la fuente nueva más parecida a las noticias (56 % de acuerdo),
  porque muchos hilos de Forocoches comentan actualidad política o de motor.

**Acuerdo entre anotadores e intervalos de confianza.** Las matrices de
confusión anotador 1 × anotadora 2 (`matrices_acuerdo_anotadores.png`)
muestran de dónde sale la Kappa baja: en noticias la anotadora 2 marcó todo
como correcto, de modo que los 7 desacuerdos están en una sola casilla. Con
intervalos al 95 % por bootstrap (`intervalos_por_fuente.png`), la diferencia
en categorías correctas entre noticias (86 %, IC 76–94 %) y WikiHow (72 %,
IC 58–84 %) es apreciable pero los intervalos se solapan, y el encaje medio es
prácticamente igual (1,91 frente a 1,89). Cuando se completen las anotaciones
de los 75 textos nuevos, el notebook las incluirá en estas tablas.

**Conclusiones de las mejoras.**

- La etiqueta real de las noticias permite medir la clasificación sin depender
  de los anotadores, y muestra que la evaluación humana del Hito 2 no
  detectaba los errores. Para próximas rondas conviene incluir siempre
  algunos casos con etiqueta conocida para controlar la calidad de la
  anotación.
- Ningún sistema es mejor en todo: el clasificador clásico gana dentro del
  dominio periodístico y el generativo generaliza mejor a otros tipos de
  página. Una opción razonable sería combinarlos, usando el TF-IDF cuando su
  confianza sea alta y el LLM en el resto de casos.
- Con cinco fuentes, la concentración en categorías comodín aparece en todas
  menos en las noticias. La taxonomía periodística es el principal límite del
  sistema, y ampliarla (hogar, viajes, educación, empleo, relaciones) es la
  mejora más clara.

## 2 de diciembre de 2026 — Hito final

### Evolución del proyecto

El proyecto ha ido evolucionando a partir del feedback recibido en cada entrega.

- **Hito 1:** se trabajó únicamente con noticias y se comprobó que existía suficiente señal temática para distinguir categorías mediante preprocesamiento y TF-IDF.
- **Hito 2:** se añadió WikiHow para salir parcialmente del dominio periodístico, se incorporó un modelo generativo para clasificar el contexto y generar anuncios y se introdujo una evaluación humana con dos anotadores.
- **Hito final:** se amplió el corpus con nuevas fuentes, se añadió un modelo base supervisado, matrices de confusión, comparación entre modelos y fuentes y análisis estadístico.

La pregunta de marketing se mantiene:

**¿Podemos mostrar publicidad relevante según el contenido de una página web sin utilizar datos personales ni historial de navegación del usuario?**

### Ampliación del corpus

Siguiendo el feedback del Hito 2, se aumentó tanto el tamaño como la variedad del corpus.

El corpus final contiene **3.406 documentos** procedentes de cinco fuentes:

- 2.048 noticias.
- 500 artículos de WikiHow.
- 258 publicaciones de Reddit.
- 300 hilos de Forocoches.
- 300 páginas de blogs.

Las nuevas fuentes introducen lenguaje más coloquial, opiniones personales, consultas, textos de distinta longitud y contenidos menos estructurados que las noticias.

La muestra de evaluación pasó de 100 a **175 textos**, añadiendo 25 textos de Reddit, 25 de foros y 25 de blogs.

### Pipeline final

El flujo general del proyecto queda definido como:

**ingesta → limpieza → representación → clasificación contextual → generación de anuncio → validación → evaluación → análisis comparativo**

Los datos originales se conservan y los resultados derivados se almacenan en archivos separados para facilitar la reproducibilidad.

### Representación y modelo base

Para disponer de una línea base comparable con el modelo generativo se utilizó:

**TF-IDF con unigramas y bigramas + Regresión Logística.**

El clasificador se entrenó con las noticias etiquetadas del corpus.

En las 50 noticias de la muestra de evaluación obtuvo:

- Exactitud: **92 %**
- F1 macro: **0,92**

En un test adicional de 400 noticias obtuvo aproximadamente:

- Exactitud: **93 %**
- F1 macro: **0,93**

### Modelo generativo

Se mantuvo Claude Opus 5.5 como componente generativo.

El modelo realiza dos tareas:

1. asigna una categoría contextual;
2. genera un anuncio breve relacionado con el contenido.

Se utiliza el mismo prompt para todos los textos y se exige una salida estructurada:

`CATEGORIA: ...`

`ANUNCIO: ...`

En las 50 noticias con etiqueta real, Claude obtuvo:

- Exactitud: **82 %**
- F1 macro: **0,79**

### Comparación entre modelos

Dentro del dominio periodístico, el modelo clásico obtiene mejores resultados que Claude:

| Sistema | Exactitud | F1 macro |
|---|---:|---:|
| Claude | 82 % | 0,79 |
| TF-IDF + Regresión Logística | 92 % | 0,92 |

Sin embargo, la comparación mediante el test exacto de **McNemar** obtuvo:

**p = 0,125**

Por tanto, con una muestra de 50 noticias no existe suficiente evidencia estadística para afirmar que la diferencia observada sea significativa.

Este resultado muestra que un modelo más complejo no tiene por qué ser siempre mejor. El clasificador supervisado aprende directamente las convenciones del dataset, mientras que Claude interpreta principalmente el significado del texto.

### Matrices de confusión y análisis de errores

Se añadieron matrices de confusión para estudiar no solo cuántos errores se producen, sino también entre qué categorías.

Los errores del modelo generativo en noticias se concentran especialmente en categorías próximas entre sí, por ejemplo:

- `economy` frente a `politics`;
- `tech` frente a `sport`;
- `military` frente a `tech`.

Algunos casos son además discutibles porque la categoría original del dataset representa la sección periodística y no siempre el tema que parece más evidente al leer el texto.

### Comparación entre fuentes

El análisis por fuente muestra un cambio importante al salir del dominio periodístico.

La confianza media del clasificador TF-IDF es aproximadamente:

- news: **0,65**
- WikiHow: **0,24**
- Reddit: **0,18**
- foro: **0,28**
- blog: **0,21**

También disminuye el acuerdo entre TF-IDF y Claude fuera de las noticias.

Esto sugiere que un modelo supervisado entrenado únicamente con noticias pierde seguridad cuando cambia el tipo de contenido.

No obstante, al no disponer de una etiqueta real para todas las fuentes externas, este análisis no permite
### Reparto del trabajo

**Jaime**
- ampliación del corpus con Reddit, Forocoches y blogs;
- desarrollo del notebook de ampliación y analítica comparativa;
- implementación del baseline TF-IDF + Regresión Logística;
- matrices de confusión, comparación entre modelos y pruebas estadísticas;
- participación como anotador 1.

**Isabella**
- participación como anotadora 2;
- evaluación de los textos de la ampliación;
- revisión de resultados y documentación del proyecto final;
- creación de la guía de anotación y de la model card;
- actualización del README y de la bitácora;
- preparación e interpretación de los resultados para la presentación final.

Ambos integrantes participaron en la definición del problema de marketing, la discusión de los resultados y las decisiones metodológicas del proyecto.