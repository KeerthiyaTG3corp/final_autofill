import io
import requests
import pdfplumber
import docx
import re
from googleapiclient.http import MediaIoBaseDownload
from rag.auth import get_drive_service
import pytesseract
from PIL import Image


def _clean_text(text: str) -> str:
    text = re.sub(r"-\n", "", text)        # fix hyphenated breaks
    text = re.sub(r"\n+", "\n", text)      # normalize newlines
    return " ".join(text.split())         # normalize whitespace


def load_url_file(url: str) -> str:
    """
    Loads evidence from:
    - Google Drive file links
    - Public PDF / DOCX URLs (even if redirected)
    """

    # ---------------- Google Drive links ----------------
    if "drive.google.com" in url:
        file_id = _extract_drive_id(url)
        return _load_drive_file(file_id)

    # ---------------- Public URLs ----------------
    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/pdf,application/octet-stream,*/*"
    }
    
    r = requests.get(url, headers=headers, allow_redirects=True)
    r.raise_for_status()

    content_type = r.headers.get("Content-Type", "").lower()
    data = io.BytesIO(r.content)

    # Detect by content-type, not URL
    if "pdf" in content_type:
        return _read_pdf(data)
    if "word" in content_type or "docx" in content_type:
        return _read_docx(data)

    raise ValueError(f"Unsupported evidence type: {content_type}")


def _extract_drive_id(url):
    if "/d/" in url:
        return url.split("/d/")[1].split("/")[0]
    if "id=" in url:
        return url.split("id=")[1].split("&")[0]
    raise ValueError("Invalid Google Drive URL")


def _load_drive_file(file_id):
    service = get_drive_service()
    meta = service.files().get(fileId=file_id, fields="mimeType").execute()

    # Google Docs
    if meta["mimeType"] == "application/vnd.google-apps.document":
        request = service.files().export_media(fileId=file_id, mimeType="text/plain")
        fh = io.BytesIO()
        downloader = MediaIoBaseDownload(fh, request)
        _download(downloader)
        return _clean_text(fh.getvalue().decode("utf-8"))

    # Google Sheets
    if meta["mimeType"] == "application/vnd.google-apps.spreadsheet":
        request = service.files().export_media(fileId=file_id, mimeType="text/csv")
        fh = io.BytesIO()
        downloader = MediaIoBaseDownload(fh, request)
        _download(downloader)
        return _clean_text(fh.getvalue().decode("utf-8"))

    # PDFs / Word files
    request = service.files().get_media(fileId=file_id)
    fh = io.BytesIO()
    downloader = MediaIoBaseDownload(fh, request)
    _download(downloader)

    if meta["mimeType"] == "application/pdf":
        return _read_pdf(fh)
    if "wordprocessingml" in meta["mimeType"]:
        return _read_docx(fh)

    raise ValueError("Unsupported Drive file")


def _download(downloader):
    done = False
    while not done:
        _, done = downloader.next_chunk()

def _read_pdf(fh):
    text = ""

    with pdfplumber.open(fh) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()

            if page_text and page_text.strip():
                # Normal text-based PDF
                text += page_text + "\n"
            else:
                # Scanned PDF → OCR
                image = page.to_image(resolution=300).original
                text += pytesseract.image_to_string(image) + "\n"

    return _clean_text(text)



def _read_docx(fh):
    d = docx.Document(fh)
    return _clean_text("\n".join(p.text for p in d.paragraphs))
