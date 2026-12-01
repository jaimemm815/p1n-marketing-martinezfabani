"""Descarga y limpia textos en español de fuentes web distintas de WikiHow.

Fuentes (todas públicas en Hugging Face):

- reddit: posts de texto de subreddits hispanohablantes
  (`Maverz/reddit-hispano-mundial-2026`, configuración `posts`).
- foro: primer mensaje (OP) de hilos de Forocoches
  (`mateo-19182/forocoches-threads-v3`), leído por páginas aleatorias con la
  API de filas de Hugging Face para no descargar el archivo completo (1,8 GB).
- blog: páginas de Blogspot, WordPress y otros blogs del rastreo web
  `HuggingFaceFW/fineweb-2` (español, `spa_Latn`, partición `test`).

Filtros comunes: idioma español (langdetect), entre MIN_PALABRAS y MAX_PALABRAS
palabras, sin duplicados y sin contenido marcado como adulto.

Uso (desde la raíz del repositorio):

    python scripts/descargar_fuentes.py

Salida: data/hito2/fuentes/{reddit,foro,blog}_sample.csv, con las columnas
text, source_type, origen (subreddit, subforo o dominio), url y n_palabras.
"""

import random
import re
import time
from pathlib import Path
from urllib.parse import urlparse

import pandas as pd
import requests
from langdetect import DetectorFactory, LangDetectException, detect

ROOT = Path(__file__).resolve().parent.parent
SALIDA = ROOT / "data" / "hito2" / "fuentes"
CACHE = ROOT / "data" / "cache"  # descargas intermedias, no versionadas

N_POR_FUENTE = 300
MIN_PALABRAS = 80
MAX_PALABRAS = 700
SEMILLA = 42

DetectorFactory.seed = SEMILLA
random.seed(SEMILLA)

ROWS_API = "https://datasets-server.huggingface.co/rows"
HF = "https://huggingface.co/datasets"


def descargar(url, destino):
    destino.parent.mkdir(parents=True, exist_ok=True)
    if not destino.exists():
        print(f"Descargando {url}")
        with requests.get(url, stream=True, timeout=120) as r:
            r.raise_for_status()
            with open(destino, "wb") as f:
                for trozo in r.iter_content(1 << 20):
                    f.write(trozo)
    return destino


def limpiar(texto):
    texto = re.sub(r"https?://\S+", "", texto or "")
    texto = re.sub(r"[*_#>`~]+", " ", texto)  # marcas de Markdown
    texto = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", texto)
    texto = re.sub(r"[ \t]+", " ", texto)
    texto = re.sub(r"\s*\n\s*", "\n", texto)
    return texto.strip()


def es_espanol(texto):
    try:
        return detect(texto[:2000]) == "es"
    except LangDetectException:
        return False


def filtrar(df, fuente, max_por_origen=None):
    df = df.copy()
    df["text"] = df["text"].map(limpiar)
    df["n_palabras"] = df["text"].str.split().str.len()
    df = df[df["n_palabras"].between(MIN_PALABRAS, MAX_PALABRAS)]
    df = df.drop_duplicates("text")
    df = df[df["text"].map(es_espanol)]
    df["source_type"] = fuente
    if max_por_origen:  # evita que un mismo subreddit o blog domine la muestra
        df = df.sample(frac=1, random_state=SEMILLA).groupby("origen").head(max_por_origen)
    n = min(N_POR_FUENTE, len(df))
    print(f"{fuente}: {len(df)} textos válidos, se toman {n}")
    return df.sample(n, random_state=SEMILLA)[["text", "source_type", "origen", "url", "n_palabras"]]


def reddit():
    ruta = descargar(
        f"{HF}/Maverz/reddit-hispano-mundial-2026/resolve/refs%2Fconvert%2Fparquet/posts/train/0000.parquet",
        CACHE / "reddit_posts.parquet",
    )
    df = pd.read_parquet(ruta)
    df = df[df["is_self"] & ~df["over_18"] & ~df["body_removed"] & df["body"].fillna("").str.len().gt(0)]
    df = df.assign(
        text=df["title"].str.strip() + ". " + df["body"],
        origen="r/" + df["subreddit"],
        url="https://www.reddit.com/comments/" + df["id"],
    )
    return filtrar(df, "reddit", max_por_origen=60)


def foro(n_paginas=40, filas_por_pagina=100):
    total = 322_896  # filas del dataset según la API de Hugging Face
    filas = []
    for offset in random.sample(range(0, total - filas_por_pagina), n_paginas):
        for intento in range(6):  # la API limita las peticiones (error 429)
            r = requests.get(ROWS_API, timeout=60, params={
                "dataset": "mateo-19182/forocoches-threads-v3", "config": "default",
                "split": "train", "offset": offset, "length": filas_por_pagina,
            })
            if r.status_code != 429:
                break
            time.sleep(10 * (intento + 1))
        r.raise_for_status()
        time.sleep(1)
        filas += [f["row"] for f in r.json()["rows"]]
    df = pd.DataFrame(filas)
    df = df[df["has_op"].fillna(False)]

    def solo_op(texto):
        # "TÍTULO: ...\n\n#1 OP: ...\n\n#2 ..." -> título + mensaje inicial
        titulo = re.search(r"T[IÍ]TULO:\s*(.+)", texto)
        op = re.search(r"#1 OP:\s*(.+?)(?=\n#\d+\b|\Z)", texto, flags=re.DOTALL)
        if not op:
            return ""
        return (titulo.group(1).strip() + ". " if titulo else "") + op.group(1).strip()

    df = df.assign(
        text=df["text"].map(solo_op),
        origen="forocoches " + df["year"].astype("Int64").astype(str),
        url=df["page_url"].fillna(""),
    )
    return filtrar(df, "foro")


DOMINIOS_BLOG = r"blogspot\.|wordpress\.com|\.blog\b|/blog/|blogs?\.|tumblr\.com|medium\.com"


def blog():
    ruta = descargar(
        f"{HF}/HuggingFaceFW/fineweb-2/resolve/main/data/spa_Latn/test/000_00000.parquet",
        CACHE / "fineweb2_spa_test.parquet",
    )
    df = pd.read_parquet(ruta, columns=["text", "url"])
    df = df[df["url"].str.contains(DOMINIOS_BLOG, case=False, regex=True)]
    df = df.assign(origen=df["url"].map(lambda u: urlparse(u).netloc))
    return filtrar(df, "blog", max_por_origen=2)


if __name__ == "__main__":
    SALIDA.mkdir(parents=True, exist_ok=True)
    for fuente, funcion in [("reddit", reddit), ("foro", foro), ("blog", blog)]:
        df = funcion()
        df.to_csv(SALIDA / f"{fuente}_sample.csv", index=False)
        print(f"Guardado {fuente}_sample.csv ({len(df)} textos)")
