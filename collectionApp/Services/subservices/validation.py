class DocumentDeliveryValidation:
    """
    Business validation layer for Document Collection Delivery.
    This class does not access the database.
    """

    @staticmethod
    def validate_user(user):
        if not user:
            return False, "User not found or session expired"

        return True, None

    @staticmethod
    def validate_date_range(filters):
        start_date = filters.get("start_date")
        end_date = filters.get("end_date")

        if start_date and end_date and start_date > end_date:
            return False, "start_date cannot be greater than end_date"

        return True, None

    @staticmethod
    def validate_filters(user, filters):
        user_is_valid, user_error = DocumentDeliveryValidation.validate_user(user)
        if not user_is_valid:
            return False, user_error

        date_is_valid, date_error = DocumentDeliveryValidation.validate_date_range(filters)
        if not date_is_valid:
            return False, date_error

        return True, None