import time

from django.db.models import Count
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import Event, ImportRecord
from .serializers import EventSerializer
from .services.archive_processor import process_upload

FILTER_MAP = {
    "serialno": "serialno",
    "version": "version",
    "account-id": "account_id",
    "account_id": "account_id",
    "instance-id": "instance_id",
    "instance_id": "instance_id",
    "srcaddr": "srcaddr",
    "dstaddr": "dstaddr",
    "srcport": "srcport",
    "dstport": "dstport",
    "protocol": "protocol",
    "packets": "packets",
    "bytes": "bytes",
    "starttime": "starttime",
    "endtime": "endtime",
    "action": "action",
    "log-status": "log_status",
    "log_status": "log_status",
}
INTEGER_FILTERS = {
    "serialno", "version", "account_id", "srcport", "dstport",
    "protocol", "packets", "bytes", "starttime", "endtime",
}


@api_view(["GET"])
def health(request):
    return Response({"status": "ok", "database": "connected"})


@api_view(["POST"])
def upload(request):
    archive = request.FILES.get("file") or request.FILES.get("archive")
    if archive is None:
        return Response({"success": False, "error": "No archive file provided."},
                        status=status.HTTP_400_BAD_REQUEST)
    try:
        result = process_upload(archive)
        return Response({"success": True, **result}, status=status.HTTP_200_OK)
    except ValueError as exc:
        return Response({"success": False, "error": str(exc)},
                        status=status.HTTP_400_BAD_REQUEST)
    except Exception:
        return Response(
            {"success": False, "error": "The archive could not be processed."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )


@api_view(["GET", "POST"])
def search(request):
    params = request.query_params if request.method == "GET" else request.data
    filters = {}
    try:
        for key, value in params.items():
            if key in {"page", "page_size"} or value in (None, ""):
                continue
            if key not in FILTER_MAP:
                continue
            field = FILTER_MAP[key]
            text = str(value).strip()
            if field in INTEGER_FILTERS:
                number = int(text)
                if number < 0:
                    raise ValueError
                filters[field] = number
            else:
                if field in {"action", "log_status"}:
                    text = text.upper()
                filters[field] = text
    except (TypeError, ValueError):
        return Response({"success": False, "error": "Invalid numeric filter value."},
                        status=status.HTTP_400_BAD_REQUEST)

    try:
        page = max(1, int(params.get("page", 1)))
        page_size = min(100, max(1, int(params.get("page_size", 25))))
    except (TypeError, ValueError):
        return Response({"success": False, "error": "Invalid pagination value."},
                        status=status.HTTP_400_BAD_REQUEST)

    started = time.perf_counter()
    queryset = Event.objects.filter(**filters)
    total = queryset.count()
    offset = (page - 1) * page_size
    records = queryset.order_by("id")[offset:offset + page_size]
    db_elapsed = time.perf_counter() - started
    data = EventSerializer(records, many=True).data
    return Response({
        "success": True,
        "total": total,
        "count": len(data),
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size,
        "search_time_seconds": round(db_elapsed, 6),
        "search_time_ms": round(db_elapsed * 1000, 3),
        "results": data,
    })


@api_view(["GET"])
def stats(request):
    latest = ImportRecord.objects.order_by("-created_at").first()
    return Response({
        "success": True,
        "event_count": Event.objects.count(),
        "file_count": latest.files_processed if latest else 0,
        "import_status": latest.status if latest else "not_imported",
        "records_imported": latest.records_imported if latest else 0,
        "invalid_records": latest.invalid_records if latest else 0,
        "skipped_duplicate_records": latest.duplicate_records if latest else 0,
        "import_duration_seconds": latest.duration_seconds if latest else 0,
    })
