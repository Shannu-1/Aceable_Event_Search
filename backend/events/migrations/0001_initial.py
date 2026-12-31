from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Event",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("serialno", models.BigIntegerField(db_index=True)),
                ("version", models.IntegerField(db_index=True)),
                ("account_id", models.BigIntegerField(db_index=True)),
                ("instance_id", models.CharField(db_index=True, max_length=64)),
                ("srcaddr", models.CharField(db_index=True, max_length=64)),
                ("dstaddr", models.CharField(db_index=True, max_length=64)),
                ("srcport", models.IntegerField(db_index=True)),
                ("dstport", models.IntegerField(db_index=True)),
                ("protocol", models.IntegerField(db_index=True)),
                ("packets", models.BigIntegerField(db_index=True)),
                ("bytes", models.BigIntegerField(db_index=True)),
                ("starttime", models.BigIntegerField(db_index=True)),
                ("endtime", models.BigIntegerField(db_index=True)),
                ("action", models.CharField(db_index=True, max_length=16)),
                ("log_status", models.CharField(db_index=True, max_length=16)),
                ("source_filename", models.CharField(db_index=True, max_length=1024)),
            ],
            options={
                "indexes": [
                    models.Index(fields=["srcaddr", "action"], name="events_even_srcaddr_6fbc2c_idx"),
                    models.Index(fields=["account_id", "instance_id"], name="events_even_account_077e82_idx"),
                ],
            },
        ),
        migrations.CreateModel(
            name="ImportRecord",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("archive_sha256", models.CharField(max_length=64, unique=True)),
                ("original_filename", models.CharField(max_length=255)),
                ("files_processed", models.IntegerField(default=0)),
                ("records_imported", models.IntegerField(default=0)),
                ("invalid_records", models.IntegerField(default=0)),
                ("duplicate_records", models.IntegerField(default=0)),
                ("duration_seconds", models.FloatField(default=0)),
                ("status", models.CharField(default="processing", max_length=16)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
        ),
    ]
