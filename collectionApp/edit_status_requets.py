
from django.utils import timezone
from collectionApp.models import EditStatusOfRequest
from fraUwApp.models import fraUser
from django.contrib import messages
from regiAPP.models import RequestType

class edit_Status_request :
    def __init__(self , token):
        self.token = token

    def create_requests_edit_status(self , form , request , request_type_name = None , request_id = None ):
        # Resolve user from request payload (defensive: try again if missing)
        user_jwt_payload = getattr(request, 'user_payload', None)
        self.user = fraUser.getUserByJwt(user_jwt_payload) if user_jwt_payload else None
        if not self.user:
            messages.error(request, "User not found.")
            return None
        if form.is_valid():
            reg_type, _ = RequestType.objects.get_or_create(name=request_type_name)
            reg = form.save(commit=False)
            reg.request_type = reg_type
            reg.requester = self.user
            # Populate required fields on the model to avoid DB integrity errors
            reg.status = "pending"
            # request_date has auto_now_add on the model, but set explicitly for clarity
            try:
                reg.request_date = timezone.now()
            except Exception:
                pass
            reg.request_id = request_id

            # request_table is required in the model. Use request path as best-effort value.
            try:
                reg.request_table = str(request.path)[:50]
            except Exception:
                reg.request_table = "unknown"

            # edited_by and status fields are required; use the current user as editor
            reg.edited_by = self.user
            # previous/new status may not be known here — use empty strings to satisfy non-null
            reg.previous_status = ""
            reg.new_status = ""

            # Save and return a minimal representation so callers can build a response
            try:
                reg.save()
            except Exception as e:
                # Log a descriptive error and return None so the caller can handle it
                # Avoid raising raw DB exceptions to the frontend
                messages.error(request, f"Failed to save edit status: {e}")
                return None

            return {
                "id": reg.id,
                "request_id": reg.request_id,
                "status": reg.status,
                "request_table": reg.request_table,
            }
        


# class edit_Status_request_approval:
            