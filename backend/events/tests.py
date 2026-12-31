import io
import tarfile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Event
from .services.event_parser import parse_line


class EventApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        Event.objects.create(
            serialno=75401, version=0, account_id=349688856,
            instance_id="eni-110090704", srcaddr="212.6.1.20",
            dstaddr="177.24.8.125", srcport=518, dstport=44860,
            protocol=5, packets=8, bytes=26708, starttime=1725800764,
            endtime=1725806595, action="REJECT", log_status="OK",
            source_filename="events/xon",
        )

    def make_tgz(self, content, name="test.tgz"):
        stream = io.BytesIO()
        with tarfile.open(fileobj=stream, mode="w:gz") as archive:
            data = content.encode()
            member = tarfile.TarInfo("events/test.log")
            member.size = len(data)
            archive.addfile(member, io.BytesIO(data))
        stream.seek(0)
        return SimpleUploadedFile(name, stream.read(), content_type="application/gzip")

    def test_parser_and_source_filename(self):
        parsed = parse_line(
            "75401 0 349688856 eni-110090704 212.6.1.20 177.24.8.125 "
            "518 44860 5 8 26708 1725800764 1725806595 REJECT OK",
            "events/xon",
        )
        self.assertIsNotNone(parsed)
        self.assertEqual(parsed["source_filename"], "events/xon")

    def test_successful_upload_and_duplicate_upload(self):
        line = "75402 4 997890729 eni-540240668 240.154.144.236 208.188.41.155 154 17753 6 3 3606052 1725830093 1725830850 ACCEPT OK\n"
        upload = self.make_tgz(line)
        response = self.client.post("/api/events/upload/", {"file": upload}, format="multipart")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["records_imported"], 1)
        response = self.client.post("/api/events/upload/", {"file": self.make_tgz(line)}, format="multipart")
        self.assertTrue(response.data["duplicate"])
        self.assertEqual(Event.objects.count(), 2)

    def test_invalid_and_corrupted_upload(self):
        response = self.client.post("/api/events/upload/", {"file": SimpleUploadedFile("bad.zip", b"bad")}, format="multipart")
        self.assertEqual(response.status_code, 400)
        response = self.client.post(
            "/api/events/upload/",
            {"file": SimpleUploadedFile("bad.tgz", b"not a gzip archive", content_type="application/gzip")},
            format="multipart",
        )
        self.assertEqual(response.status_code, 400)

    def test_all_individual_search_fields(self):
        values = {
            "serialno": "75401", "version": "0", "account-id": "349688856",
            "instance-id": "eni-110090704", "srcaddr": "212.6.1.20",
            "dstaddr": "177.24.8.125", "srcport": "518", "dstport": "44860",
            "protocol": "5", "packets": "8", "bytes": "26708",
            "starttime": "1725800764", "endtime": "1725806595",
            "action": "REJECT", "log-status": "OK",
        }
        for key, value in values.items():
            with self.subTest(field=key):
                response = self.client.get("/api/events/search/", {key: value})
                self.assertEqual(response.status_code, 200)
                self.assertGreaterEqual(response.data["total"], 1)

    def test_combined_empty_and_no_match_search(self):
        response = self.client.get("/api/events/search/", {"srcaddr": "212.6.1.20", "action": "REJECT"})
        self.assertEqual(response.data["total"], 1)
        response = self.client.get("/api/events/search/")
        self.assertEqual(response.data["total"], 1)
        response = self.client.get("/api/events/search/", {"srcaddr": "0.0.0.0"})
        self.assertEqual(response.data["total"], 0)

    def test_pagination_and_execution_time(self):
        response = self.client.get("/api/events/search/", {"page": 1, "page_size": 1})
        self.assertEqual(response.status_code, 200)
        self.assertIn("search_time_seconds", response.data)
        self.assertGreaterEqual(response.data["search_time_seconds"], 0)

    def test_invalid_numeric_search(self):
        response = self.client.get("/api/events/search/", {"srcport": "not-a-number"})
        self.assertEqual(response.status_code, 400)
