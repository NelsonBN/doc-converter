#!/bin/sh
# Converts every .epub in INPUT_DIR to Markdown (with images) or PDF.
set -eu

INPUT_DIR="${INPUT_DIR:-/.input}"
OUTPUT_DIR="${OUTPUT_DIR:-/.output}"
OUTPUT_FORMAT="${OUTPUT_FORMAT:-md}"

case "$OUTPUT_FORMAT" in
  md|pdf) ;;
  *)
    echo "ERROR: OUTPUT_FORMAT must be 'md' or 'pdf' (got '$OUTPUT_FORMAT')."
    exit 1
    ;;
esac

mkdir -p "$OUTPUT_DIR"

echo "Searching for EPUBs in $INPUT_DIR..."
echo "Files in $INPUT_DIR:"
ls -lh "$INPUT_DIR/" || echo "Directory is empty"
echo ""

count=0
for epub in "$INPUT_DIR"/*.epub; do
  [ -f "$epub" ] || continue
  filename=$(basename "$epub" .epub)

  echo "Converting: $filename.epub -> $OUTPUT_FORMAT..."

  case "$OUTPUT_FORMAT" in
    md)
      book_out="$OUTPUT_DIR/$filename"
      mkdir -p "$book_out"
      # Run inside the book folder so image links are relative, then rename
      # pandoc's media/ folder to assets/ and fix the links.
      (
        cd "$book_out"
        pandoc "$epub" -t gfm --wrap=none --extract-media=. -o "$filename.md"
        if [ -d media ]; then
          rm -rf assets
          mv media assets
          sed -i -E 's#(["(])(\./)?media/#\1assets/#g' "$filename.md"
        fi
      )
      echo "SUCCESS: $book_out/$filename.md (images -> $book_out/assets/)"
      ;;
    pdf)
      # xelatex handles Unicode characters that often fail with pdflatex.
      pandoc "$epub" --pdf-engine=xelatex -o "$OUTPUT_DIR/$filename.pdf"
      echo "SUCCESS: $OUTPUT_DIR/$filename.pdf"
      ;;
  esac
  count=$((count + 1))
done

echo ""
if [ "$count" -eq 0 ]; then
  echo "No EPUB files found in $INPUT_DIR"
  echo "Please place your EPUB files in the .input folder"
else
  echo "============================================================="
  echo "Conversion Summary: $count file(s) converted"
  echo "Output location: $OUTPUT_DIR/"
  echo "============================================================="
fi
