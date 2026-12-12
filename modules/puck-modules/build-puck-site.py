import html
import re
import shutil
from pathlib import Path
from docx import Document

# ==========================================
# HARDCODED PATHS
# ==========================================
INPUT_DIR = Path("/home/mtx/Downloads")
SITE_DIR = Path("/home/mtx/repos/c-projects/aa/alert-invest/puck-archive-site")
# ==========================================

def slugify(filename: str) -> str:
    stem = Path(filename).stem
    clean = re.sub(r"[^a-zA-Z0-9_-]+", "-", stem).strip("-")
    return clean or "document"

def docx_to_html_body(docx_path: Path) -> str:
    doc = Document(docx_path)
    parts = []

    for para in doc.paragraphs:
        text = para.text.strip()
        if not text:
            continue
        style_name = (para.style.name or "").lower()
        escaped = html.escape(text)
        if "heading 1" in style_name:
            parts.append(f"<h2>{escaped}</h2>")
        elif "heading" in style_name:
            parts.append(f"<h3>{escaped}</h3>")
        else:
            parts.append(f"<p>{escaped}</p>")

    for table in doc.tables:
        rows_html = []
        for row in table.rows:
            cells = "".join(f"<td>{html.escape(cell.text.strip())}</td>" for cell in row.cells)
            rows_html.append(f"<tr>{cells}</tr>")
        parts.append(f"<table>{''.join(rows_html)}</table>")

    return "\n".join(parts) if parts else "<p><em>(Empty document)</em></p>"

def wrap_page(title: str, body_html: str, is_index: bool = False) -> str:
    back_link = "" if is_index else '<p><a href="../index.html">&larr; Back to Archive Index</a></p>'
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{html.escape(title)}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            line-height: 1.6;
            max-width: 900px;
            margin: 40px auto;
            padding: 0 20px;
            color: #1f2328;
        }}
        h1 {{ border-bottom: 2px solid #d0d7de; padding-bottom: 10px; }}
        h2 {{ margin-top: 32px; color: #0969da; }}
        ul {{ padding-left: 20px; }}
        li {{ margin: 6px 0; }}
        a {{ color: #0969da; text-decoration: none; }}
        a:hover {{ text-decoration: underline; }}
        table {{ border-collapse: collapse; width: 100%; margin: 16px 0; }}
        td, th {{ border: 1px solid #d0d7de; padding: 8px; text-align: left; }}
        .gallery img {{ max-width: 100%; height: auto; border: 1px solid #d0d7de; margin: 10px 0 24px; display: block; }}
    </style>
</head>
<body>
    {back_link}
    <h1>{html.escape(title)}</h1>
    {body_html}
    {back_link}
</body>
</html>
"""

def build_site():
    docs_dir = SITE_DIR / "docs"
    assets_dir = SITE_DIR / "assets"
    docs_dir.mkdir(parents=True, exist_ok=True)
    assets_dir.mkdir(parents=True, exist_ok=True)

    doc_links = []
    pdf_links = []
    image_items = []

    files = sorted(f for f in INPUT_DIR.iterdir() if f.is_file() and not f.name.startswith("."))

    for file_path in files:
        ext = file_path.suffix.lower()

        if ext == ".docx":
            page_name = f"{slugify(file_path.name)}.html"
            out_file = docs_dir / page_name
            try:
                content_html = docx_to_html_body(file_path)
                out_file.write_text(wrap_page(file_path.stem, content_html), encoding="utf-8")
                doc_links.append((file_path.name, f"docs/{page_name}"))
                print(f"Converted DOCX: {file_path.name}")
            except Exception as e:
                print(f"Skipped DOCX ({e}): {file_path.name}")

        elif ext == ".pdf":
            safe_name = f"{slugify(file_path.name)}.pdf"
            shutil.copy2(file_path, assets_dir / safe_name)
            pdf_links.append((file_path.name, f"assets/{safe_name}"))
            print(f"Copied PDF:     {file_path.name}")

        elif ext in {".jpg", ".jpeg", ".png"}:
            safe_name = f"{slugify(file_path.name)}{ext}"
            shutil.copy2(file_path, assets_dir / safe_name)
            image_items.append((file_path.name, f"assets/{safe_name}"))
            print(f"Copied Image:   {file_path.name}")

    # Build main index.html
    index_sections = []

    if doc_links:
        items = "\n".join(f'<li><a href="{href}">{html.escape(name)}</a></li>' for name, href in doc_links)
        index_sections.append(f"<h2>Documents &amp; Emails ({len(doc_links)})</h2><ul>{items}</ul>")

    if pdf_links:
        items = "\n".join(f'<li><a href="{href}">{html.escape(name)}</a></li>' for name, href in pdf_links)
        index_sections.append(f"<h2>PDF Files ({len(pdf_links)})</h2><ul>{items}</ul>")

    if image_items:
        imgs = "\n".join(
            f'<h3>{html.escape(name)}</h3><a href="{href}"><img src="{href}" alt="{html.escape(name)}"></a>'
            for name, href in image_items
        )
        index_sections.append(f"<h2>Images &amp; Screenshots ({len(image_items)})</h2><div class='gallery'>{imgs}</div>")

    index_html = wrap_page("Puck Research & Email Archive", "\n".join(index_sections), is_index=True)
    (SITE_DIR / "index.html").write_text(index_html, encoding="utf-8")
    print(f"\nDone! Website generated at: {SITE_DIR}/index.html")

if __name__ == "__main__":
    build_site()
