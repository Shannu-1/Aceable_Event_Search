import hashlib
import tarfile
import time
from pathlib import PurePosixPath

from django.db import transaction

from events.models import Event, ImportRecord
from .event_parser import parse_line

MAX_ARCHIVE_SIZE = 256 * 1024 * 1024
MAX_UNCOMPRESSED_SIZE = 512 * 1024 * 1024
MAX_FILES = 1000
BATCH_SIZE = 5000


def numeric(value):
    number = int(value)
    if number < 0:
        raise ValueError("Negative integer")
    return number


def process_upload(upload):
    started = time.perf_counter()
    if not upload.name.lower().endswith(".tgz"):
        raise ValueError("Only .tgz archives are supported.")
    if upload.size > MAX_ARCHIVE_SIZE:
        raise ValueError("Archive exceeds the 256 MB upload limit.")

    digest = hashlib.sha256()
    for chunk in upload.chunks():
        digest.update(chunk)
    archive_hash = digest.hexdigest()
    existing = ImportRecord.objects.filter(archive_sha256=archive_hash).first()
    if existing:
        return {
            "duplicate": True,
            "archive": existing.original_filename,
            "files_processed": existing.files_processed,
            "records_imported": existing.records_imported,
            "invalid_records": existing.invalid_records,
            "skipped_duplicate_records": existing.duplicate_records,
            "import_duration_seconds": existing.duration_seconds,
            "status": existing.status,
        }

    record = ImportRecord.objects.create(
        archive_sha256=archive_hash,
        original_filename=upload.name,
        status="processing",
    )
    upload.seek(0)
    files_processed = 0
    invalid_records = 0
    records_imported = 0
    batch = []

    try:
        with tarfile.open(fileobj=upload, mode="r:gz") as archive:
            members = archive.getmembers()
            regular_members = [m for m in members if m.isfile()]
            if not regular_members:
                raise ValueError("Archive contains no files.")
            if len(regular_members) > MAX_FILES:
                raise ValueError("Archive contains too many files.")

            total_uncompressed = sum(m.size for m in regular_members)
            if total_uncompressed > MAX_UNCOMPRESSED_SIZE:
                raise ValueError("Uncompressed archive exceeds the 512 MB limit.")

            with transaction.atomic():
                for member in regular_members:
                    path = PurePosixPath(member.name)
                    if path.is_absolute() or ".." in path.parts:
                        invalid_records += 1
                        continue
                    source_name = path.as_posix()
                    stream = archive.extractfile(member)
                    if stream is None:
                        continue
                    files_processed += 1
                    try:
                        text_stream = (line.decode("utf-8", "replace") for line in stream)
                        for line in text_stream:
                            if not line.strip():
                                continue
                            parsed = parse_line(line, source_name)
                            if parsed is None:
                                invalid_records += 1
                                continue
                            batch.append(Event(**parsed))
                            if len(batch) >= BATCH_SIZE:
                                Event.objects.bulk_create(batch, batch_size=BATCH_SIZE)
                                records_imported += len(batch)
                                batch.clear()
                    finally:
                        stream.close()
                if batch:
                    Event.objects.bulk_create(batch, batch_size=BATCH_SIZE)
                    records_imported += len(batch)
                    batch.clear()
    except (tarfile.TarError, EOFError, OSError) as exc:
        record.status = "failed"
        record.duration_seconds = time.perf_counter() - started
        record.save(update_fields=["status", "duration_seconds"])
        raise ValueError("Corrupted or invalid archive.") from exc
    except Exception:
        record.status = "failed"
        record.duration_seconds = time.perf_counter() - started
        record.save(update_fields=["status", "duration_seconds"])
        raise

    record.files_processed = files_processed
    record.records_imported = records_imported
    record.invalid_records = invalid_records
    record.duplicate_records = 0
    record.duration_seconds = time.perf_counter() - started
    record.status = "completed"
    record.save()
    return {
        "duplicate": False,
        "archive": upload.name,
        "files_processed": files_processed,
        "records_imported": records_imported,
        "invalid_records": invalid_records,
        "skipped_duplicate_records": 0,
        "import_duration_seconds": round(record.duration_seconds, 6),
        "status": record.status,
    }
