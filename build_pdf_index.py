"""
build_pdf_index.py

Builds a simple GitHub Pages landing page for a folder of PDF files.

Default folder:
    E:\specs

Output:
    E:\specs\index.html

Typical use:
    python build_pdf_index.py

Then commit/push the whole specs folder to GitHub and enable GitHub Pages.
"""

from pathlib import Path
from html import escape
from datetime import datetime


# Change this if your folder is somewhere else
PDF_FOLDER = Path(r"E:\specs")

# Output file created inside the same folder
OUTPUT_FILE = PDF_FOLDER / "index.html"


def human_size(num_bytes: int) -> str:
    """Return a readable file size."""
    size = float(num_bytes)
    for unit in ["B", "KB", "MB", "GB"]:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def build_index() -> None:
    if not PDF_FOLDER.exists():
        raise FileNotFoundError(f"Folder not found: {PDF_FOLDER}")

    pdfs = sorted(PDF_FOLDER.glob("*.pdf"), key=lambda p: p.name.lower())

    rows = []
    for pdf in pdfs:
        name = pdf.name
        title = pdf.stem.replace("_", " ").replace("-", " ")
        size = human_size(pdf.stat().st_size)

        rows.append(
            f"""        <tr>
            <td><a href="{escape(name)}">{escape(title)}</a></td>
            <td>{escape(name)}</td>
            <td>{size}</td>
        </tr>"""
        )

    if rows:
        table_body = "\n".join(rows)
    else:
        table_body = """        <tr>
            <td colspan="3">No PDF files found in this folder.</td>
        </tr>"""

    generated_time = datetime.now().strftime("%Y-%m-%d %H:%M")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>PDF Specifications</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">

    <style>
        body {{
            font-family: Arial, sans-serif;
            max-width: 1100px;
            margin: 40px auto;
            padding: 0 20px;
            line-height: 1.5;
            color: #222;
            background: #fafafa;
        }}

        h1 {{
            margin-bottom: 0.2em;
        }}

        .meta {{
            color: #666;
            margin-bottom: 1.5em;
        }}

        table {{
            width: 100%;
            border-collapse: collapse;
            background: white;
        }}

        th, td {{
            border: 1px solid #ddd;
            padding: 10px;
            text-align: left;
            vertical-align: top;
        }}

        th {{
            background: #f0f0f0;
        }}

        a {{
            color: #0645ad;
            text-decoration: none;
            font-weight: bold;
        }}

        a:hover {{
            text-decoration: underline;
        }}

        .count {{
            font-weight: bold;
        }}
    </style>
</head>

<body>
    <h1>PDF Specifications</h1>

    <p class="meta">
        <span class="count">{len(pdfs)}</span> PDF file(s). Page generated: {generated_time}.
    </p>

    <table>
        <thead>
            <tr>
                <th>Document</th>
                <th>File name</th>
                <th>Size</th>
            </tr>
        </thead>
        <tbody>
{table_body}
        </tbody>
    </table>
</body>
</html>
"""

    OUTPUT_FILE.write_text(html, encoding="utf-8")
    print(f"Created: {OUTPUT_FILE}")
    print(f"Found {len(pdfs)} PDF file(s).")


if __name__ == "__main__":
    build_index()
