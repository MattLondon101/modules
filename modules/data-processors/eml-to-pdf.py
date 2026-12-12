import base64
import email
import html
from email import policy
from pathlib import Path
from bs4 import BeautifulSoup
from weasyprint import HTML

# ==========================================
# HARDCODED PATHS (Edit these as needed)
# ==========================================
INPUT_DIR = Path("/home/mtx/Downloads/oldpuckemails")  # Verify if /repos/ is needed
OUTPUT_DIR = None  # None = save PDFs next to the .eml files
INCLUDE_SUBFOLDERS = False  # Set to True to also convert .eml files in subdirectories
# ==========================================


def extract_email_content(eml_path: Path) -> str:
    with open(eml_path, "rb") as f:
        msg = email.message_from_binary_file(f, policy=policy.default)

    headers = {
        "From": msg.get("From", ""),
        "To": msg.get("To", ""),
        "Cc": msg.get("Cc", ""),
        "Date": msg.get("Date", ""),
        "Subject": msg.get("Subject", "(No Subject)"),
    }

    html_body = None
    plain_body = None
    cid_images = {}

    for part in msg.walk():
        content_type = part.get_content_type()
        disposition = str(part.get("Content-Disposition", ""))
        content_id = part.get("Content-ID")

        if content_id and content_type.startswith("image/"):
            cid = content_id.strip("<>")
            payload = part.get_payload(decode=True)
            if payload:
                b64_data = base64.b64encode(payload).decode("ascii")
                cid_images[cid] = f"data:{content_type};base64,{b64_data}"
            continue

        if "attachment" in disposition:
            continue

        if content_type == "text/html" and html_body is None:
            html_body = part.get_content()
        elif content_type == "text/plain" and plain_body is None:
            plain_body = part.get_content()

    if html_body:
        soup = BeautifulSoup(html_body, "html.parser")
        for img in soup.find_all("img"):
            src = img.get("src", "")
            if src.startswith("cid:"):
                cid_key = src[4:]
                if cid_key in cid_images:
                    img["src"] = cid_images[cid_key]
        body_markup = str(soup)
    else:
        escaped_text = html.escape(plain_body or "(Empty email body)")
        body_markup = f"<pre style='white-space: pre-wrap; font-family: sans-serif;'>{escaped_text}</pre>"

    header_rows = "".join(
        f"<tr><td class='label'>{k}:</td><td>{html.escape(v)}</td></tr>"
        for k, v in headers.items()
        if v
    )

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            @page {{ margin: 0.6in; }}
            body {{ font-family: Arial, Helvetica, sans-serif; font-size: 11pt; color: #222; }}
            .email-headers {{
                width: 100%;
                border-collapse: collapse;
                margin-bottom: 18px;
                padding-bottom: 12px;
                border-bottom: 2px solid #ccc;
                font-size: 10pt;
            }}
            .email-headers td {{ padding: 3px 6px; vertical-align: top; }}
            .email-headers td.label {{ font-weight: bold; width: 75px; color: #555; }}
            img {{ max-width: 100%; height: auto; }}
        </style>
    </head>
    <body>
        <table class="email-headers">{header_rows}</table>
        <div class="email-body">{body_markup}</div>
    </body>
    </html>
    """


def convert_all_eml(input_dir: Path, output_dir: Path | None = None, recursive: bool = False):
    if not input_dir.is_dir():
        print(f"Error: Directory '{input_dir}' does not exist.")
        return

    iterator = input_dir.rglob("*") if recursive else input_dir.iterdir()
    eml_files = sorted(
        f for f in iterator if f.is_file() and f.suffix.lower() == ".eml"
    )

    if not eml_files:
        print(f"No .eml files found in '{input_dir}'.")
        return

    print(f"Found {len(eml_files)} .eml file(s). Converting...")

    for eml_file in eml_files:
        dest_dir = output_dir if output_dir else eml_file.parent
        dest_dir.mkdir(parents=True, exist_ok=True)
        pdf_path = dest_dir / f"{eml_file.stem}.pdf"

        try:
            full_html = extract_email_content(eml_file)
            HTML(string=full_html, base_url=str(eml_file.parent)).write_pdf(pdf_path)
            print(f"Converted: '{eml_file.name}' -> '{pdf_path.name}'")
        except Exception as e:
            print(f"Failed: '{eml_file.name}' ({e})")


if __name__ == "__main__":
    convert_all_eml(INPUT_DIR, OUTPUT_DIR, INCLUDE_SUBFOLDERS)
