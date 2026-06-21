# Restriction_Approval.py
from django.shortcuts import get_object_or_404
from regiAPP.models import RequestType, ServideskRegistration, Notification, userAllowedRequests
from fraUwApp.models import fraUser  # Fixed import name
from django.utils import timezone
from django.core.exceptions import ValidationError
from datetime import datetime
from .utils import handle_form_reg

class Request_RestrictionAdmin:
    def __init__(self, request):
        self.request = request
        # ensure we always have a dict-like payload to avoid AttributeError
        self.user_payload = getattr(request, 'user_payload', {}) or {}
        # protect getUserByJwt call; fall back to None if it fails
        try:
            self.user = fraUser.getUserByJwt(self.user_payload)
        except Exception:
            self.user = None
        # use case-insensitive lookup for RequestType
        self.request_type = RequestType.objects.filter(name__iexact="Restriction")
        #print("Request Type:", self.request_type)

    def admin_request_Restriction(self, status_filter=None, start_date=None, end_date=None):
        print("User JWT Payload:", self.user_payload)
        
        admin_requests = ServideskRegistration.objects.filter(
            request_type__in=self.request_type
        ).order_by('-created_at')
        # print("Admin Requests:", admin_requests)

        # Normalize status values so UI-provided strings match DB values
        if status_filter:
            normalized = str(status_filter).strip().lower()
            status_map = {
                "pending": "pending",
                "done": "Done",
                "rejected": "rejected",
                "collection approve": "collection Approve",
                "collection rejected": "collection rejected",
                "reviewers approve": "reviewers Approve",
                "reviewers rejected": "reviewers rejected",
                "risk approve": "risk approve",
                "risk rejected": "risk rejected",
            }
            mapped_status = status_map.get(normalized)
            if mapped_status:
                admin_requests = admin_requests.filter(status__iexact=mapped_status)

        # Apply created_at date range filter
        if start_date and end_date:
            try:
                admin_requests = admin_requests.filter(created_at__date__range=[start_date, end_date])
            except Exception:
                # If filtering fails, skip date filtering to avoid returning zero records unintentionally
                pass
        elif start_date:
            admin_requests = admin_requests.filter(created_at__date=start_date)

        return admin_requests

    def admin_show_detail(self, pk):
        reg_request = get_object_or_404(ServideskRegistration, pk=pk)
        return reg_request

    def get_request(self, pk):
        return get_object_or_404(ServideskRegistration, pk=pk)

    def approve(self, pk, comments=None, tax_value=None):
        reg_request = self.get_request(pk)
        departments = [d.lower() for d in self.user_payload.get("departments", [])] if isinstance(self.user_payload, dict) else []
       
        

        if 'collection' in departments:
            reg_request.status = "collection Approve"
            reg_request.collection_updated_at = timezone.now()
            reg_request.collection_approver = self.user
            
        
            
        elif 'reviewers' in departments:
            reg_request.status = "reviewers Approve"
            reg_request.reviewers_updated_at = timezone.now()
            reg_request.reviewers_approver = self.user
            
        elif 'risk' in departments:
            reg_request.status = "Done"
            reg_request.risk_updated_at = timezone.now()
            reg_request.risk_approver = self.user
            
            print("Handling form registration for risk approval")
            print(reg_request.collection_number)
            
            try:
                handle_form_reg(reg_request)
                reg_request.save()
            except ValidationError as e:
                # Re-raise to be caught at view level
                raise ValidationError(str(e))
            except Exception as e:
                # Log other exceptions
                print(f"Error in handle_form_reg: {e}")
                raise ValidationError(f"An error occurred while processing the request: {str(e)}")



        # elif 'it' in departments:
        #     reg_request.status = "Done"
        #     reg_request.approver = self.user
        #     reg_request.updated_at = timezone.now()
        
        if comments:
            reg_request.comments_updated = comments
        reg_request.save()
        return reg_request
    
    def reject(self, pk, comments=None):
        reg_request = self.get_request(pk)
        departments = [d.lower() for d in self.user_payload.get("departments", [])] if isinstance(self.user_payload, dict) else []
        print("Reject called. User departments (normalized):", departments)
        if 'collection' in departments:
            reg_request.status = "collection rejected"
            reg_request.collection_updated_at = timezone.now()
            reg_request.collection_approver = self.user
        elif 'reviewers' in departments:
            reg_request.status = "reviewers rejected"
            reg_request.reviewers_updated_at = timezone.now()
            reg_request.reviewers_approver = self.user
        elif 'Risk' in departments:
            reg_request.status = "risk rejected"
            reg_request.risk_updated_at = timezone.now()
            reg_request.risk_approver = self.user

        elif 'it' in departments:
            reg_request.status = "IT rejected"
            reg_request.approver = self.user
            reg_request.updated_at = timezone.now()
        if comments:
            reg_request.comments_updated = comments
        reg_request.save()
        return reg_request
    def serialize_request(self, request_obj):
        """
        Convert a RestrictionRequest object to a serializable dictionary.
        """
        return {
            "id": getattr(request_obj, "id", None),
            "serial": getattr(request_obj, "serial", None),
            "status": getattr(request_obj, "status", None),
            "created_by": getattr(request_obj, "created_by", None),
            "created_at": getattr(request_obj, "created_at", None),
            "updated_at": getattr(request_obj, "updated_at", None),
            "comment": getattr(request_obj, "comment", ""),
        }
    

    
    def build_timeline(self, request_obj):
        """Build a timeline of all approval steps for a restriction request."""
        timeline = []
        
        # Add creation step
        if request_obj.created_at:
            timeline.append({
                'step': 'Created',
                'user': getattr(request_obj.requester, 'username', 'unknown'),
                'timestamp': request_obj.created_at.isoformat(),
            })
        
        # Add collection approval step
        if request_obj.collection_updated_at:
            timeline.append({
                'step': 'Collection',
                'user': getattr(request_obj.collection_approver, 'username', 'unknown'),
                'timestamp': request_obj.collection_updated_at.isoformat(),
            })
        
        # Add reviewers approval step
        if request_obj.reviewers_updated_at:
            timeline.append({
                'step': 'Reviewers',
                'user': getattr(request_obj.reviewers_approver, 'username', 'unknown'),
                'timestamp': request_obj.reviewers_updated_at.isoformat(),
            })
        
        # Add risk approval step
        if request_obj.risk_updated_at:
            timeline.append({
                'step': 'Risk',
                'user': getattr(request_obj.risk_approver, 'username', 'unknown'),
                'timestamp': request_obj.risk_updated_at.isoformat(),
            })
        
        # Add final IT approval step
        if request_obj.updated_at:
            timeline.append({
                'step': 'Done',
                'user': getattr(request_obj.approver, 'username', 'unknown'),
                'timestamp': request_obj.updated_at.isoformat(),
            })
        
        # Sort timeline by timestamp
        timeline.sort(key=lambda x: x['timestamp'])
        
        # Calculate durations between steps
        for i in range(1, len(timeline)):
            try:
                prev_time = timeline[i-1]['timestamp']
                curr_time = timeline[i]['timestamp']
                duration = (
                    datetime.fromisoformat(curr_time) - 
                    datetime.fromisoformat(prev_time)
                )
                timeline[i]['duration_from_prev'] = str(duration)
            except Exception:
                timeline[i]['duration_from_prev'] = None
                
        return timeline






