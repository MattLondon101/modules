from pathlib import Path
from docx import Document
from pypdf import PdfReader

# ==========================================
# HARDCODED SETTINGS
# ==========================================
BASE_DIR = Path.home() / "Downloads" / "Puck"
MERGED_OUT_DIR = Path("/home/mtx/repos/c-projects/aa/puck-archive-site/merged")
# ==========================================


def shift_folders(base_dir: Path):
    numeric_dirs = sorted(
        (int(d.name), d) for d in base_dir.iterdir()
        if d.is_dir() and d.name.isdigit()
    )

    for num, folder in reversed(numeric_dirs):
        new_path = base_dir / str(num + 1)
        folder.rename(new_path)
        print(f"Renamed: '{folder.name}' -> '{new_path.name}'")

    uploaded_dir = base_dir / "uploaded_1"
    if uploaded_dir.is_dir():
        target_one = base_dir / "1"
        uploaded_dir.rename(target_one)
        print("Renamed: 'uploaded_1' -> '1'")


def append_docx_content(target_doc: Document, docx_path: Path):
    sub_doc = Document(docx_path)
    for para in sub_doc.paragraphs:
        if para.text.strip():
            target_doc.add_paragraph(para.text)
    for table in sub_doc.tables:
        new_tbl = target_doc.add_table(rows=len(table.rows), cols=len(table.columns))
        for r_idx, row in enumerate(table.rows):
            for c_idx, cell in enumerate(row.cells):
                new_tbl.cell(r_idx, c_idx).text = cell.text


def append_pdf_content(target_doc: Document, pdf_path: Path):
    reader = PdfReader(pdf_path)
    for page_num, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if text:
            target_doc.add_paragraph(f"[Page {page_num}]")
            for line in text.splitlines():
                if line.strip():
                    target_doc.add_paragraph(line)
        else:
            target_doc.add_paragraph(f"[Page {page_num}: Scanned image / no selectable text]")


def merge_numbered_folders(base_dir: Path, out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)

    numeric_dirs = sorted(
        (int(d.name), d) for d in base_dir.iterdir()
        if d.is_dir() and d.name.isdigit()
    )

    for num, folder in numeric_dirs:
        files = sorted(
            f for f in folder.iterdir()
            if f.is_file() and f.suffix.lower() in {".docx", ".pdf"}
        )
        if not files:
            continue

        merged_doc = Document()
        merged_doc.add_heading(f"Puck Archive - Batch {num} ({len(files)} files)", level=0)

        for file_path in files:
            merged_doc.add_heading(f"FILE: {file_path.name}", level=1)
            try:
                if file_path.suffix.lower() == ".docx":
                    append_docx_content(merged_doc, file_path)
                elif file_path.suffix.lower() == ".pdf":
                    append_pdf_content(merged_doc, file_path)
            except Exception as e:
                merged_doc.add_paragraph(f"[Error reading {file_path.name}: {e}]")

            merged_doc.add_page_break()

        out_file = out_dir / f"Puck_Batch_{num}.docx"
        merged_doc.save(out_file)
        print(f"Created: '{out_file.name}' from folder '{num}' ({len(files)} files)")


if __name__ == "__main__":
    # shift_folders(BASE_DIR)  # Already completed on the previous run!
    merge_numbered_folders(BASE_DIR, MERGED_OUT_DIR)
    print(f"\nDone! Upload the 8 files in '{MERGED_OUT_DIR}' + your 12 images (20 sources total).")
