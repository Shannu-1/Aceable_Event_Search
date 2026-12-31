from django.db import models


class Event(models.Model):
    serialno = models.BigIntegerField(db_index=True)
    version = models.IntegerField(db_index=True)
    account_id = models.BigIntegerField(db_index=True)
    instance_id = models.CharField(max_length=64, db_index=True)
    srcaddr = models.CharField(max_length=64, db_index=True)
    dstaddr = models.CharField(max_length=64, db_index=True)
    srcport = models.IntegerField(db_index=True)
    dstport = models.IntegerField(db_index=True)
    protocol = models.IntegerField(db_index=True)
    packets = models.BigIntegerField(db_index=True)
    bytes = models.BigIntegerField(db_index=True)
    starttime = models.BigIntegerField(db_index=True)
    endtime = models.BigIntegerField(db_index=True)
    action = models.CharField(max_length=16, db_index=True)
    log_status = models.CharField(max_length=16, db_index=True)
    source_filename = models.CharField(max_length=1024, db_index=True)

    class Meta:
        indexes = [
            models.Index(fields=["srcaddr", "action"]),
            models.Index(fields=["account_id", "instance_id"]),
        ]


class ImportRecord(models.Model):
    archive_sha256 = models.CharField(max_length=64, unique=True)
    original_filename = models.CharField(max_length=255)
    files_processed = models.IntegerField(default=0)
    records_imported = models.IntegerField(default=0)
    invalid_records = models.IntegerField(default=0)
    duplicate_records = models.IntegerField(default=0)
    duration_seconds = models.FloatField(default=0)
    status = models.CharField(max_length=16, default="processing")
    created_at = models.DateTimeField(auto_now_add=True)
