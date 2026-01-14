# test_auth.py
from rag.auth import get_drive_service

service = get_drive_service()
print("Drive service OK:", service is not None)
