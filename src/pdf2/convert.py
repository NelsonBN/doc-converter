"""Converts every .pdf in INPUT_DIR to Markdown and extracts images to assets/."""
import glob
import os
import sys
import time

import pymupdf4llm

input_dir = os.environ.get("INPUT_DIR", "/.input")
output_dir = os.environ.get("OUTPUT_DIR", "/.output")
output_format = os.environ.get("OUTPUT_FORMAT", "md")

if output_format == "pdf":
    print("pdf -> pdf is not supported, ignoring (pdf2 only produces md).")
    sys.exit(0)
if output_format != "md":
    print(f"ERROR: OUTPUT_FORMAT must be 'md' or 'pdf' (got '{output_format}').")
    sys.exit(1)

os.makedirs(output_dir, exist_ok=True)

print(f"Searching for PDFs in {input_dir}...")
pdfs = sorted(glob.glob(os.path.join(input_dir, "*.pdf")))
print(f"Files in {input_dir}: {len(pdfs)} pdf(s)\n")



def ensure_dir(path, attempts=5):
    """mkdir -p that tolerates the transient EEXIST Docker Desktop bind mounts
    raise on Windows when the folder was just created/removed on the host."""
    for attempt in range(attempts):
        try:
            os.makedirs(path, exist_ok=True)
            return
        except FileExistsError:
            if os.path.isdir(path):
                return
            time.sleep(0.5)
    os.makedirs(path, exist_ok=True)


count = 0
for pdf in pdfs:
    name = os.path.splitext(os.path.basename(pdf))[0]
    book_out = os.path.join(output_dir, name)
    print(f"Converting: {name}.pdf -> md...")
    try:
        ensure_dir(book_out)
        # Relative image_path keeps the links in the .md relative to the file.
        os.chdir(book_out)
        md = pymupdf4llm.to_markdown(
            pdf, write_images=True, image_path="assets", image_format="png"
        )
    except Exception as exc:  # keep going with the remaining files
        print(f"FAILED: {name}.pdf ({exc})")
        continue
    with open(f"{name}.md", "w", encoding="utf-8") as fh:
        fh.write(md)
    images = len(os.listdir("assets")) if os.path.isdir("assets") else 0
    print(f"SUCCESS: {book_out}/{name}.md (images: {images} -> {book_out}/assets/)")
    count += 1

print()
if count == 0:
    print(f"No PDF files converted from {input_dir}")
    print("Please place your PDF files in the .input folder")
else:
    print("=" * 61)
    print(f"Conversion Summary: {count} file(s) converted")
    print(f"Output location: {output_dir}/")
    print("=" * 61)
