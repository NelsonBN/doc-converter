# Doc Converter

Docker-based tools to batch-convert EPUB and PDF files to Markdown (or PDF). Drop files into `.input/`, run the converter, pick up results from `.output/`.

## Folder Structure

```bash
doc-converter/
├── .input/              # Place source files here before running
└── .output/             # Converted files appear here
```

## Configuration

Input and output folders are read from `.env` (optional). Defaults are `./.input` and `./.output`.

```bash
cp .env.example .env   # then edit INPUT_PATH / OUTPUT_PATH / OUTPUT_FORMAT
```

| Variable | Default | Description |
|---|---|---|
| `INPUT_PATH` | `./.input` | Folder with the files to convert |
| `OUTPUT_PATH` | `./.output` | Folder where results are written |
| `OUTPUT_FORMAT` | `md` | `md` or `pdf`. `pdf` applies to epub2 only; pdf2 ignores it (pdf -> pdf is not supported) |


## All-in-One

Convert all EPUBs and PDFs in one command:

```bash
docker compose up --build
```


## epub2 - EPUB to Markdown or PDF

Converts every `.epub` file in `.input/` using [Pandoc](https://pandoc.org/) (`OUTPUT_FORMAT=md` or `pdf`).

**Input:** `.input/*.epub`

**Output** (per file):
```bash
# OUTPUT_FORMAT=md
.output/
└── <filename>/
  ├── <filename>.md     # Markdown content
  └── assets/           # Extracted images (if any)

# OUTPUT_FORMAT=pdf
.output/<filename>.pdf
```

```bash
docker compose up --build epub2
```


## pdf2 - PDF to Markdown

Converts every `.pdf` file in `.input/` using [pymupdf4llm](https://github.com/pymupdf/pymupdf4llm), which extracts the images and links them in the Markdown (PyMuPDF is AGPL-3.0). Pandoc can't read PDFs (it only writes them), so it isn't used here. `OUTPUT_FORMAT=pdf` is ignored. Scanned PDFs have no OCR.

**Input:** `.input/*.pdf`

**Output** (per file):
```bash
.output/
└── <filename>/
  ├── <filename>.md     # Markdown content with image links
  └── assets/           # Extracted images (if any)
```

```bash
docker compose up --build pdf2
```
