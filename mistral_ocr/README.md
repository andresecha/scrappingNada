# Transcripción del corpus con Mistral OCR

Transcribe los PDF del corpus con **Mistral OCR** (`mistral-ocr-latest`), siguiendo la
metodología de la guía ARIANE (notebook *Methodologie-de-la-recherche-Numerique*):
`files.upload` → `files.get_signed_url` → `client.ocr.process` → `page.markdown`.

Por cada `corpus/<fuente>/.../<doc>.pdf` genera
`corpus/<fuente>/mistral/<doc>.md`, `.txt` y `.json`.

## 1. Configurar la API Key

Copia el ejemplo y pon tu clave (de https://console.mistral.ai/):

```bash
cp mistral_ocr/config.example.json mistral_ocr/config.json
# edita mistral_ocr/config.json -> "MISTRAL_API_KEY": "tu_clave"
```

`config.json` está en `.gitignore` (no se sube al repo). Alternativas a config.json:
variable de entorno `export MISTRAL_API_KEY=...` o un archivo `.env`.

> El `config.example.json` **no** debe contener la clave real (es el que se versiona).

## 2. Instalar dependencias (entorno aislado recomendado)

El SDK de OCR usa la API `client.ocr.process` de **mistralai 1.x**. Para no chocar con
otros paquetes (p. ej. `mistral-vibe`, que fija `mistralai==2.1.3`), se usa un venv propio:

```bash
python3 -m venv mistral_ocr/.venv
mistral_ocr/.venv/bin/pip install -r mistral_ocr/requirements.txt pymupdf
```

(Ya creado en este proyecto: `mistral_ocr/.venv`, también en `.gitignore`.)

## 3. Ejecutar

```bash
# Solo los PDF inadecuados/escaneados detectados en la verificación (por defecto):
mistral_ocr/.venv/bin/python mistral_ocr/transcribe.py

# Todo el corpus (¡cuidado con el coste, ~miles de páginas!):
mistral_ocr/.venv/bin/python mistral_ocr/transcribe.py --all

# Una sola fuente, o archivos concretos:
mistral_ocr/.venv/bin/python mistral_ocr/transcribe.py --source vigipallia
mistral_ocr/.venv/bin/python mistral_ocr/transcribe.py --file corpus/sfap/pdf/X.pdf

# Ver qué haría, sin llamar a la API (gratis):
mistral_ocr/.venv/bin/python mistral_ocr/transcribe.py --all --dry-run
```

- **Reanudable**: omite los que ya tienen `.txt` de salida (usa `--overwrite` para rehacer).
- Manifiesto de resultados: `corpus/_MISTRAL_OCR_manifest.csv`.
- Reintentos con backoff y pausa configurable (`request_delay_seconds`, `max_retries`).

## Opciones de `config.json`

| Clave | Efecto |
|-------|--------|
| `scope` | `flagged` (escaneados/inadecuados) · `all` · `none` |
| `include_image_base64` | `true` para guardar también las imágenes extraídas |
| `max_pages_per_doc` | límite de páginas por documento (0 = sin límite) |
| `formats` | formatos de salida: `md`, `txt`, `json` |

## Verificado

Probado de extremo a extremo (3 PDF escaneados, 0 errores). El *Rapport d'activité 2023*
del CNSPFV, que PyMuPDF/tesseract dejaban **vacío**, se transcribió con **64 819 caracteres**
y estructura Markdown (títulos, sumario).

> Nota: para el *Lexique mortel* (Calaméo), muy estilizado, Mistral OCR rinde poco
> (lee las páginas como imágenes). Ahí es mejor el texto vectorial SVG ya extraído en
> `corpus/calameo/Lexique-mortel_Plateforme-VIP.txt`.
