import io
import re
import pdfplumber
import pytesseract
from PIL import Image
from googleapiclient.http import MediaIoBaseDownload
from rag.auth import get_drive_service

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


def _clean_text(text: str) -> str:
    # Fix broken hyphenated line breaks
    text = re.sub(r"-\n", "", text)

    # Remove random newlines
    text = re.sub(r"\n+", "\n", text)

    # Normalize whitespace
    return " ".join(text.split())


def _download_file(service, file_id):
    request = service.files().get_media(fileId=file_id)
    fh = io.BytesIO()
    downloader = MediaIoBaseDownload(fh, request)

    done = False
    while not done:
        _, done = downloader.next_chunk()

    fh.seek(0)
    return fh


def extract_text(file_id: str, mime_type: str) -> str:
    service = get_drive_service()

    # -------- Google Docs --------
    if mime_type == "application/vnd.google-apps.document":
        request = service.files().export_media(fileId=file_id, mimeType="text/plain")
        fh = io.BytesIO()
        downloader = MediaIoBaseDownload(fh, request)

        done = False
        while not done:
            _, done = downloader.next_chunk()

        return _clean_text(fh.getvalue().decode("utf-8"))

    # -------- Google Sheets --------
    if mime_type == "application/vnd.google-apps.spreadsheet":
        request = service.files().export_media(fileId=file_id, mimeType="text/csv")
        fh = io.BytesIO()
        downloader = MediaIoBaseDownload(fh, request)

        done = False
        while not done:
            _, done = downloader.next_chunk()

        csv_text = fh.getvalue().decode("utf-8")
        lines = []
        for row in csv_text.splitlines():
            cols = [c.strip() for c in row.split(",") if c.strip()]
            if cols:
                lines.append(" | ".join(cols))

        return _clean_text("\n".join(lines))

    # -------- PDF --------
    if mime_type == "application/pdf":
        fh = _download_file(service, file_id)
        text = ""
        with pdfplumber.open(fh) as pdf:
            for page in pdf.pages:
                text += (page.extract_text() or "") + "\n"
        return _clean_text(text)

    # -------- Images (OCR) --------
    if mime_type.startswith("image/"):
        fh = _download_file(service, file_id)
        image = Image.open(fh)
        text = pytesseract.image_to_string(image)
        return _clean_text(text)

    raise ValueError(f"Unsupported file type: {mime_type}")
