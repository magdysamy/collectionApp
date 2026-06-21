from rest_framework import serializers
from .models import DocumentCollectionDelivery


class DocumentCollectionDeliveryFilterSerializer(serializers.Serializer):
    start_date = serializers.DateField(required=False)
    end_date = serializers.DateField(required=False)
    customer_segment_code = serializers.CharField(required=False, allow_blank=True)
    broker_segment_code = serializers.CharField(required=False, allow_blank=True)
    document_number = serializers.CharField(required=False, allow_blank=True)
    page = serializers.IntegerField(required=False, min_value=1, default=1)
    page_size = serializers.IntegerField(required=False, min_value=1, max_value=100, default=10)


class DocumentCollectionDeliverySerializer(serializers.ModelSerializer):
    request_id = serializers.IntegerField(source="policy_request.request_id", read_only=True)
    requested_by = serializers.CharField(source="policy_request.requested_by.username", read_only=True)

    class Meta:
        model = DocumentCollectionDelivery
        fields = [
            "id",
            "policy_number",
            "policy_id",
            "status",
            "issue_date",
            "effective_date",
            "expiry_date",
            "insured",
            "beneficiary",
            "broker",
            "agent_type",
            "gross_premium",
            "net_premium",
            "gross_premium_lc",
            "net_premium_lc",
            "sum_insured",
            "sum_insured_lc",
            "fra_status",
            "branch",
            "lob",
            "sent_by",
            "sent_date",
            "received_by",
            "received_date",
            "request_id",
            "requested_by",
        ]