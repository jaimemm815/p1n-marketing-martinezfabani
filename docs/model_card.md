# Model Card — Sistema de publicidad contextual

## 1. Objetivo

El sistema analiza el contenido textual de una página web para:

1. asignar una categoría contextual;
2. generar un anuncio breve relacionado con ese contenido.

La finalidad es mostrar publicidad relevante sin utilizar datos personales ni historial de navegación del usuario.

## 2. Pregunta de marketing

**¿Podemos mostrar publicidad relevante según el contenido de una página web, sin necesidad de utilizar información personal del usuario?**

## 3. Unidad de análisis

La unidad de análisis es el documento completo.

El corpus final contiene **3.406 documentos en español** procedentes de:

- noticias;
- WikiHow;
- Reddit;
- Forocoches;
- blogs.

## 4. Representación

Para el modelo base se utiliza **TF-IDF**, incluyendo unigramas y bigramas.

Esta representación convierte cada documento en un vector basado en la importancia de sus términos.

## 5. Modelo base

El modelo base es:

**TF-IDF + Regresión Logística**

Se entrena con noticias etiquetadas en 12 categorías.

En la muestra de 50 noticias obtuvo:

- Exactitud: **92 %**
- F1 macro: **0,92**

En un test adicional de 400 noticias obtuvo aproximadamente:

- Exactitud: **93 %**
- F1 macro: **0,93**

## 6. Modelo generativo

Se utiliza **Claude Opus 5.5** para:

1. elegir una categoría contextual entre las 12 disponibles;
2. generar un anuncio de una o dos frases relacionado con el texto.

El prompt se mantiene constante para todos los documentos y exige el formato:

`CATEGORIA: ...`

`ANUNCIO: ...`

En las 50 noticias con etiqueta real, el modelo generativo obtuvo:

- Exactitud: **82 %**
- F1 macro: **0,79**

## 7. Comparación de modelos

En noticias, el modelo clásico obtiene mejores resultados que Claude.

Sin embargo, la comparación mediante el test exacto de McNemar dio:

**p = 0,125**

Por tanto, con esta muestra no existe evidencia suficiente para afirmar que la diferencia observada sea estadísticamente significativa.

## 8. Cambio de dominio

El clasificador TF-IDF funciona mejor en noticias porque se entrena con ese mismo tipo de texto.

Cuando se aplica a WikiHow, Reddit, foros y blogs:

- disminuye su confianza media;
- aumenta el desacuerdo con Claude;
- aparecen más categorías utilizadas como “cajón de sastre”.

Esto indica que el cambio de dominio es una limitación importante.

## 9. Evaluación humana

Los anuncios y categorías se evalúan mediante anotación humana.

Se utilizan:

- porcentaje de acuerdo;
- Cohen’s Kappa;
- Kappa ponderada para el encaje del anuncio.

El Hito 2 mostró que un acuerdo porcentual alto puede coexistir con una Kappa baja si las respuestas están muy concentradas o los criterios de los anotadores no están bien calibrados.

## 10. Principales errores

Los errores se concentran especialmente en:

- categorías semánticamente cercanas;
- textos fuera del dominio periodístico;
- contenidos que no tienen una categoría adecuada.

Ejemplos observados:

- `economy` frente a `politics`;
- `tech` frente a `sport`;
- `military` frente a `tech`;
- bricolaje, relaciones o mascotas forzados dentro de categorías existentes.

## 11. Uso previsto

El sistema está pensado como una prueba académica de publicidad contextual basada en PLN.

Puede utilizarse para:

- clasificar el tema de una página;
- generar propuestas de anuncios contextuales;
- comparar modelos clásicos y generativos;
- estudiar el efecto del cambio de dominio.

## 12. Uso no previsto

El sistema no debe utilizarse para afirmar que un anuncio:

- aumentará ventas;
- aumentará conversiones;
- aumentará CTR;
- producirá un efecto causal sobre el comportamiento del usuario.

Para comprobar estos efectos sería necesario realizar un experimento, por ejemplo un A/B test.

## 13. Limitaciones

- La taxonomía de 12 categorías fue diseñada originalmente para noticias.
- No todas las fuentes externas disponen de una etiqueta real.
- El modelo generativo puede producir asignaciones razonables pero distintas de la etiqueta del dataset.
- La evaluación humana puede contener subjetividad.
- El corpus no representa toda la diversidad de la web.
- Los textos de Reddit y foros pueden contener lenguaje ofensivo o contenido sensible.
- El sistema no evalúa impacto económico real.

## 14. Recomendación final

Los resultados sugieren utilizar un sistema híbrido:

- **clasificador clásico** cuando el dominio es conocido y la confianza es alta;
- **modelo generativo** cuando el texto está fuera del dominio o es más diverso.

Antes de un uso real sería necesario ampliar la taxonomía, mejorar la guía de anotación y realizar una evaluación experimental de marketing.