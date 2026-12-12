import mailbox
import re
from email import policy
from email.parser import BytesParser
from pathlib import Path
from bs4 import BeautifulSoup

# ==========================================
# HARDCODED PATHS (Edit these as needed)
# ==========================================
INPUT_DIR = Path("/home/mtx/Downloads/takeout-20261211T223536Z-1-001/Takeout/Mail")  # Folder containing your .mbox files
OUTPUT_DIR = Path("/home/mtx/Downloads/takeout-20261211T223536Z-1-001/Takeout/extracted_emails_txt")
# ==========================================


def sanitize_filename(name: str, max_length: int = 80) -> str:
    cleaned = re.sub(r'[\\/*?:"<>|\r\n]+', "_", name).strip()
    return (cleaned or "no_subject")[:max_length]


def get_clean_text(msg) -> str:
    plain_text = None
    html_text = None

    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            disposition = str(part.get("Content-Disposition", ""))
            if "attachment" in disposition:
                continue
            if content_type == "text/plain" and plain_text is None:
                plain_text = part.get_content()
            elif content_type == "text/html" and html_text is None:
                html_text = part.get_content()
    else:
        content_type = msg.get_content_type()
        if content_type == "text/plain":
            plain_text = msg.get_content()
        elif content_type == "text/html":
            html_text = msg.get_content()

    if plain_text:
        return plain_text.strip()
    if html_text:
        soup = BeautifulSoup(html_text, "html.parser")
        return soup.get_text(separator="\n", strip=True)
    return "(No readable text body)"


def convert_mbox_files(input_dir: Path, output_dir: Path):
    mbox_files = sorted(input_dir.glob("*.mbox"))
    if not mbox_files:
        print(f"No .mbox files found in '{input_dir}'.")
        return

    for mbox_path in mbox_files:
        # Create a subfolder per .mbox file (e.g., extracted_emails_txt/aa - Freelance_Puck/)
        target_folder = output_dir / mbox_path.stem
        target_folder.mkdir(parents=True, exist_ok=True)

        mbox = mailbox.mbox(mbox_path)
        print(f"Processing '{mbox_path.name}' ({len(mbox)} emails)...")

        for idx, message in enumerate(mbox, start=1):
            # Re-parse with modern policy for clean header/body decoding
            msg = BytesParser(policy=policy.default).parsebytes(bytes(message))

            subject = msg.get("Subject", "(No Subject)")
            sender = msg.get("From", "")
            recipient = msg.get("To", "")
            date = msg.get("Date", "")
            body = get_clean_text(msg)

            safe_subj = sanitize_filename(subject)
            txt_path = target_folder / f"{idx:04d}_{safe_subj}.txt"

            content = (
                f"From: {sender}\n"
                f"To: {recipient}\n"
                f"Date: {date}\n"
                f"Subject: {subject}\n"
                f"{'-' * 60}\n\n"
                f"{body}\n"
            )
            txt_path.write_text(content, encoding="utf-8")

        print(f"Saved {len(mbox)} text files to '{target_folder}'")


if __name__ == "__main__":
    convert_mbox_files(INPUT_DIR, OUTPUT_DIR)
