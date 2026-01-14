import json
import hashlib
from rag.auth import get_drive_service


TRACKER_FILE = "tracker.json"
EVIDENCE_FOLDER_ID = "1VIV1bpTma5EjetTmuO75tKQaHtU8vHtH"


def _load_tracker():
    try:
        with open(TRACKER_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def _save_tracker(data):
    with open(TRACKER_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def _hash_text(text: str) -> str:
    normalized = " ".join(text.split())  # normalize whitespace
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def list_drive_files():
    """
    Lists only files inside the evidence folder.
    """
    service = get_drive_service()
    results = []
    page_token = None

    query = f"'{EVIDENCE_FOLDER_ID}' in parents and trashed = false"

    while True:
        resp = service.files().list(
            q=query,
            fields="nextPageToken, files(id, name, mimeType, modifiedTime)",
            pageToken=page_token
        ).execute()

        results.extend(resp.get("files", []))
        page_token = resp.get("nextPageToken")

        if not page_token:
            break

    return results


def sync_drive(transcript_map: dict):
    """
    transcript_map:
      file_id -> extracted transcript text
    """
    tracker = _load_tracker()

    new_files = []
    updated_files = []
    unchanged_files = []

    for file_id, transcript in transcript_map.items():
        content_hash = _hash_text(transcript)

        if file_id not in tracker:
            new_files.append(file_id)
        elif tracker[file_id]["hash"] != content_hash:
            updated_files.append(file_id)
        else:
            unchanged_files.append(file_id)

        tracker[file_id] = {
            "hash": content_hash
        }

    _save_tracker(tracker)

    return {
        "new": new_files,
        "updated": updated_files,
        "unchanged": unchanged_files
    }
