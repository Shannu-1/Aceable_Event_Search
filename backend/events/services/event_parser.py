import ipaddress

FIELD_NAMES = (
    "serialno", "version", "account_id", "instance_id", "srcaddr",
    "dstaddr", "srcport", "dstport", "protocol", "packets",
    "bytes", "starttime", "endtime", "action", "log_status",
)
INTEGER_FIELDS = set(FIELD_NAMES[:3]) | set(FIELD_NAMES[6:13])


def parse_line(line, source_filename):
    parts = line.strip().split()
    if len(parts) != 15:
        return None
    try:
        from .archive_processor import numeric
        values = {
            "serialno": numeric(parts[0]),
            "version": numeric(parts[1]),
            "account_id": numeric(parts[2]),
            "instance_id": parts[3],
            "srcaddr": parts[4],
            "dstaddr": parts[5],
            "srcport": numeric(parts[6]),
            "dstport": numeric(parts[7]),
            "protocol": numeric(parts[8]),
            "packets": numeric(parts[9]),
            "bytes": numeric(parts[10]),
            "starttime": numeric(parts[11]),
            "endtime": numeric(parts[12]),
            "action": parts[13].upper(),
            "log_status": parts[14].upper(),
            "source_filename": source_filename,
        }
        ipaddress.ip_address(values["srcaddr"])
        ipaddress.ip_address(values["dstaddr"])
    except (ValueError, TypeError):
        return None
    if values["action"] not in {"ACCEPT", "REJECT"}:
        return None
    if values["log_status"] not in {"OK", "FAIL"}:
        return None
    return values
