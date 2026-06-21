from collectionApp.serializers import DocumentCollectionDeliverySerializer
from collectionApp.Services.subservices.base import DocumentDeliveryBaseService


class DocumentDeliveryService:
    """
    Public service used by the API view.
    """

    @staticmethod
    def get_documents(user, filters):
        result = DocumentDeliveryBaseService.get_paginated_documents(
            user=user,
            filters=filters
        )

        if not result["success"]:
            return result

        queryset = result["data"]["results"]

        serializer = DocumentCollectionDeliverySerializer(
            queryset,
            many=True
        )

        result["data"]["results"] = serializer.data

        return result