# Guía de anotación

Esta guía define los criterios usados para evaluar manualmente las categorías generadas y el encaje de los anuncios.

## 1. Categoría correcta

Variable: `categoria_correcta`

- `1`: la categoría representa de forma razonable el tema principal del texto.
- `0`: la categoría está claramente equivocada o se ha elegido solo porque no existe una categoría mejor.

### Ejemplos

- Texto sobre fútbol → `sport` → `1`
- Texto sobre coches → `motor` → `1`
- Texto sobre relaciones personales → `fashion` → `0`
- Texto sobre bricolaje → `play` → `0` si la categoría se usa solo como cajón de sastre

## 2. Encaje del anuncio

Variable: `encaje_anuncio`

- `2`: el anuncio encaja claramente con el contenido de la página.
- `1`: existe relación, pero es parcial, genérica o algo forzada.
- `0`: el anuncio no tendría sentido en esa página.

La evaluación del anuncio se hace por separado de la categoría. Por tanto, una categoría puede ser incorrecta y, aun así, el anuncio puede encajar con el contenido concreto.

## 3. Comentarios

La columna `comentario` se utiliza solo cuando el caso es dudoso o aporta información útil sobre el error.

Ejemplos:

- “La categoría es demasiado genérica para este contenido.”
- “El anuncio encaja, aunque la categoría asignada no representa bien el tema principal.”
- “Falta una categoría específica de hogar/bricolaje.”
- “El texto podría pertenecer razonablemente a más de una categoría.”

## 4. Anotación independiente

Cada anotador debe evaluar los textos sin consultar las respuestas del otro.

Después se comparan las anotaciones mediante:

- porcentaje de acuerdo;
- Cohen’s Kappa para `categoria_correcta`;
- Kappa ponderada para `encaje_anuncio`.

## 5. Aprendizaje del Hito 2

En el Hito 2 observamos que un porcentaje alto de acuerdo no implicaba necesariamente una Kappa alta.

Esto ocurrió porque muchas respuestas se concentraban en las categorías positivas y porque los anotadores no siempre consideraban problemáticos los mismos casos.

Para mejorar la fiabilidad de la evaluación, en el hito final se documentan explícitamente los criterios y se revisan ejemplos dudosos.