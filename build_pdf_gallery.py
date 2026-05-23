"""
build_pdf_gallery.py

Creates a responsive GitHub Pages gallery for PDFs in E:\specs.

Features:
- Scans all PDF files in E:\specs
- Creates a thumbnail image from page 1 of each PDF
- Builds index.html as a responsive thumbnail gallery
- Links each thumbnail/title directly to the PDF

Requirements:
    pip install pymupdf

Typical use:
    cd E:\specs
    python build_pdf_gallery.py

Then:
    git add .
    git commit -m "Update PDF gallery"
    git push
"""

from pathlib import Path
from html import escape
from datetime import datetime
import re

try:
    import fitz  # PyMuPDF
except ImportError as exc:
    raise SystemExit(
        "PyMuPDF is required.\n\n"
        "Install it with:\n"
        "    pip install pymupdf\n"
    ) from exc


PDF_FOLDER = Path(r"E:\specs")
THUMBNAIL_FOLDER = PDF_FOLDER / "thumbnails"
OUTPUT_FILE = PDF_FOLDER / "index.html"


def safe_stem(filename: str) -> str:
    """Create a safe thumbnail filename from a PDF filename."""
    stem = Path(filename).stem.lower()
    stem = re.sub(r"[^a-z0-9]+", "-", stem)
    stem = stem.strip("-")
    return stem or "pdf"


def title_from_filename(pdf_path: Path) -> str:
    """Create a readable title from the filename."""
    return pdf_path.stem.replace("_", " ").replace("-", " ").strip()


def human_size(num_bytes: int) -> str:
    """Return a readable file size."""
    size = float(num_bytes)
    for unit in ["B", "KB", "MB", "GB"]:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def make_thumbnail(pdf_path: Path, thumbnail_path: Path) -> None:
    """
    Render page 1 of the PDF as a PNG thumbnail.

    Skips regeneration if the thumbnail is newer than the PDF.
    """
    if thumbnail_path.exists() and thumbnail_path.stat().st_mtime >= pdf_path.stat().st_mtime:
        return

    doc = fitz.open(pdf_path)
    try:
        if doc.page_count == 0:
            return

        page = doc.load_page(0)
        matrix = fitz.Matrix(0.35, 0.35)
        pix = page.get_pixmap(matrix=matrix, alpha=False)

        thumbnail_path.parent.mkdir(parents=True, exist_ok=True)
        pix.save(thumbnail_path)
    finally:
        doc.close()


def build_gallery() -> None:
    if not PDF_FOLDER.exists():
        raise FileNotFoundError(f"Folder not found: {PDF_FOLDER}")

    THUMBNAIL_FOLDER.mkdir(exist_ok=True)

    pdfs = sorted(PDF_FOLDER.glob("*.pdf"), key=lambda p: p.name.lower())

    cards = []

    for pdf in pdfs:
        safe_name = safe_stem(pdf.name)
        thumbnail = THUMBNAIL_FOLDER / f"{safe_name}.png"

        make_thumbnail(pdf, thumbnail)

        title = title_from_filename(pdf)
        size = human_size(pdf.stat().st_size)

        pdf_href = escape(pdf.name)
        thumb_href = escape(f"thumbnails/{thumbnail.name}")

        cards.append(
            f"""        <article class="card">
            <a href="{pdf_href}" target="_blank" class="thumb-link">
                <img src="{thumb_href}" alt="Front cover of {escape(title)}" loading="lazy">
            </a>
            <div class="card-body">
                <a href="{pdf_href}" target="_blank" class="title">{escape(title)}</a>
                <p class="details">{escape(pdf.name)} · {size}</p>
            </div>
        </article>"""
        )

    if cards:
        gallery = "\n".join(cards)
    else:
        gallery = """        <p>No PDF files found in this folder.</p>"""

    generated_time = datetime.now().strftime("%Y-%m-%d %H:%M")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>PDF Specifications Library</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">

    <style>
        :root {{
            --bg: #f6f7f9;
            --card: #ffffff;
            --text: #1f2937;
            --muted: #6b7280;
            --border: #e5e7eb;
            --link: #0645ad;
        }}

        * {{
            box-sizing: border-box;
        }}

        body {{
            margin: 0;
            font-family: Arial, sans-serif;
            color: var(--text);
            background: var(--bg);
            line-height: 1.45;
        }}

        header {{
            max-width: 1250px;
            margin: 0 auto;
            padding: 32px 20px 18px;
        }}

        h1 {{
            margin: 0 0 8px;
            font-size: clamp(1.8rem, 3vw, 2.6rem);
        }}

        .meta {{
            margin: 0;
            color: var(--muted);
        }}

        main {{
            max-width: 1250px;
            margin: 0 auto;
            padding: 0 20px 40px;
        }}

        .gallery {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
            gap: 22px;
            align-items: start;
        }}

        .card {{
            background: var(--card);
            border: 1px solid var(--border);
            border-radius: 14px;
            overflow: hidden;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }}

        .card:hover {{
            transform: translateY(-3px);
            box-shadow: 0 8px 18px rgba(0, 0, 0, 0.10);
        }}

        .thumb-link {{
            display: block;
            background: #e5e7eb;
            border-bottom: 1px solid var(--border);
        }}

        img {{
            display: block;
            width: 100%;
            aspect-ratio: 1 / 1.36;
            object-fit: contain;
            background: white;
        }}

        .card-body {{
            padding: 12px 13px 14px;
        }}

        .title {{
            display: block;
            color: var(--link);
            font-weight: bold;
            text-decoration: none;
            font-size: 0.98rem;
        }}

        .title:hover {{
            text-decoration: underline;
        }}

        .details {{
            margin: 7px 0 0;
            color: var(--muted);
            font-size: 0.78rem;
            overflow-wrap: anywhere;
        }}

        @media (min-width: 1150px) {{
            .gallery {{
                grid-template-columns: repeat(5, 1fr);
            }}
        }}
    </style>
</head>

<body>
    <header>
        <h1>PDF Specifications Library</h1>
        <p class="meta">{len(pdfs)} PDF file(s). Page generated: {generated_time}.</p>
    </header>

    <main>
        <section class="gallery">
{gallery}
        </section>
    </main>
</body>
</html>
"""

    OUTPUT_FILE.write_text(html, encoding="utf-8")
    print(f"Created: {OUTPUT_FILE}")
    print(f"Thumbnails saved in: {THUMBNAIL_FOLDER}")
    print(f"Found {len(pdfs)} PDF file(s).")


if __name__ == "__main__":
    build_gallery()
