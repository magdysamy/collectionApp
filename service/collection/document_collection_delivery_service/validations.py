from collectionApp.models import DocumentCollectionDelivery


def validate_document(document: dict):
    """
    Validate collected document before insert.
    """

    if not document.get("request_id"):
        return False, "Request ID is missing"

    if not document.get("policy_number"):
        return False, "Policy Number is missing"

    already_exists = DocumentCollectionDelivery.objects.filter(
        policy_number=document["policy_number"]
    ).exists()

    if already_exists:
        return False, "Document already exists"

    return True, None