from pathlib import Path
from docx import Document

# ==========================================
# HARDCODED SETTINGS
# ==========================================
TARGET_DIR = Path("/home/mtx/repos/c-projects/aa/puck-archive-site/dirs/1")
OUTPUT_FILE = Path("/home/mtx/repos/c-projects/aa/puck-archive-site/merged/Merged_Folder_1_Docs.docx")
# ==========================================

def merge_docx_only(target_dir: Path, output_file: Path):
    output_file.parent.mkdir(parents=True, exist_ok=True)

    docx_files = sorted(
        f for f in target_dir.iterdir()
        if f.is_file()
        and f.suffix.lower() == ".docx"
        and f.name != output_file.name
    )

    if not docx_files:
        print(f"No .docx files found in '{target_dir}'.")
        return

    merged_doc = Document()
    merged_doc.add_heading(f"Merged Documents ({len(docx_files)} files)", level=0)

    for doc_path in docx_files:
        merged_doc.add_heading(f"FILE: {doc_path.name}", level=1)
        try:
            sub_doc = Document(doc_path)
            for para in sub_doc.paragraphs:
                if para.text.strip():
                    merged_doc.add_paragraph(para.text)
            for table in sub_doc.tables:
                new_tbl = merged_doc.add_table(rows=len(table.rows), cols=len(table.columns))
                for r_idx, row in enumerate(table.rows):
                    for c_idx, cell in enumerate(row.cells):
                        new_tbl.cell(r_idx, c_idx).text = cell.text
        except Exception as e:
            merged_doc.add_paragraph(f"[Error reading {doc_path.name}: {e}]")

        merged_doc.add_page_break()
        print(f"Added: {doc_path.name}")

    merged_doc.save(output_file)
    print(f"\nDone! Saved {len(docx_files)} merged .docx files to:\n{output_file}")

if __name__ == "__main__":
    merge_docx_only(TARGET_DIR, OUTPUT_FILE)
