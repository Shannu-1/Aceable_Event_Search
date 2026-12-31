from rest_framework import serializers
from .models import Event


class EventSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = [
            "serialno", "version", "account_id", "instance_id",
            "srcaddr", "dstaddr", "srcport", "dstport", "protocol",
            "packets", "bytes", "starttime", "endtime", "action",
            "log_status", "source_filename",
        ]

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["account-id"] = data["account_id"]
        data["log-status"] = data["log_status"]
        return data
