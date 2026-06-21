from django.core.paginator import Paginator

from collectionApp.Services.subservices.repository import DocumentDeliveryRepository
from collectionApp.Services.subservices.validation import DocumentDeliveryValidation


class DocumentDeliveryBaseService:
    """
    Main business logic for getting Document Collection Delivery records.
    """

    @staticmethod
    def get_paginated_documents(user, filters):
        is_valid, error_message = DocumentDeliveryValidation.validate_filters(
            user=user,
            filters=filters
        )

        if not is_valid:
            return {
                "success": False,
                "message": error_message,
                "data": None
            }

        queryset = DocumentDeliveryRepository.get_documents_queryset(
            user=user,
            filters=filters
        )

        page = filters.get("page", 1)
        page_size = filters.get("page_size", 10)

        paginator = Paginator(queryset, page_size)
        page_obj = paginator.get_page(page)

        return {
            "success": True,
            "message": "Success",
            "data": {
                "results": page_obj.object_list,
                "pagination": {
                    "page": page_obj.number,
                    "page_size": page_size,
                    "total_pages": paginator.num_pages,
                    "total_records": paginator.count,
                    "has_next": page_obj.has_next(),
                    "has_previous": page_obj.has_previous(),
                }
            }
        }