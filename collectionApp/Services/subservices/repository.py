from django.utils import timezone
from collectionApp.models import DocumentCollectionDelivery


class DocumentDeliveryRepository:
    """
    Database access layer for Document Collection Delivery.
    Returns QuerySets only.
    """

    @staticmethod
    def get_documents_queryset(user, filters):
        queryset = DocumentCollectionDelivery.objects.filter(
            policy_request__requested_by=user
        ).select_related(
            "policy_request",
            "policy_request__requested_by"
        ).order_by("-issue_date", "-id")

        start_date = filters.get("start_date")
        end_date = filters.get("end_date")
        document_number = filters.get("document_number")
        customer_segment_code = filters.get("customer_segment_code")
        broker_segment_code = filters.get("broker_segment_code")

        if start_date:
            queryset = queryset.filter(issue_date__gte=start_date)

        if end_date:
            queryset = queryset.filter(issue_date__lte=end_date)

        if not start_date and not end_date:
            today = timezone.localdate()
            queryset = queryset.filter(issue_date=today)

        if document_number:
            queryset = queryset.filter(policy_number__icontains=document_number)

        if customer_segment_code:
            queryset = queryset.filter(insured__icontains=customer_segment_code)

        if broker_segment_code:
            queryset = queryset.filter(broker__icontains=broker_segment_code)

        return queryset