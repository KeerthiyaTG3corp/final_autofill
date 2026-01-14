from rag.drive_sync import sync_drive

# Fake transcripts for testing hashing logic
transcripts = {
    "file_1": "Vendor has ISO 27001 certification",
    "file_2": "Encryption is used at rest and in transit"
}

result = sync_drive(transcripts)
print(result)
