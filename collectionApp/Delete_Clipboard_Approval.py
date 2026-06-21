# from django.shortcuts import redirect
from regiAPP.models import RequestType, ServideskRegistration, Notification , RequestType, userAllowedRequests
from fraUwApp.models import fraUser
from django.shortcuts import get_object_or_404, redirect
# from django.contrib import messages
from django.utils import timezone
from Auth.utils.data_context import ActionContext, user_context, resource_context, AuthorizationResponse
from django.db import connection
from datetime import date


class Request_DeleteClipboardA_dmin:
    def __init__(self, request):
        self.request = request
        self.token = request.COOKIES.get('token')
        self.user_payload = request.user_payload
        self.user = fraUser.getUserByJwt(self.user_payload)

        # فلترة الريكوست تايب
        self.request_type = RequestType.objects.filter(name="Delete Clipboard")
        print("Request Type:", self.request_type)
        

    def admin_request_DeleteClipboard(self, status_filter=None, date_filter=None, admin_requests=None):
        print("User JWT Payload:", self.user_payload)
        # Build base queryset and apply optional filters only when provided
        base_qs = ServideskRegistration.objects.filter(request_type__in=self.request_type)

        # Apply date filter if provided
        if date_filter:
            base_qs = base_qs.filter(created_at__date=date_filter)

        # Apply status filter only when provided (None or empty => no status filter)
        if status_filter:
            # allow both exact and UI-friendly values; caller may pass UI string
            base_qs = base_qs.filter(status=status_filter)

        # Role-based exclusions / customizations
        departments = self.user_payload.get("departments", []) or []
        if '*' in departments or 'collection' in departments:
            admin_requests = base_qs
        elif 'financial' in departments:
            admin_requests = base_qs.exclude(status__in=["pending"])
        elif 'Risk' in departments or 'IT' in departments:
            admin_requests = base_qs.exclude(status__in=["collection Approve", "pending"])
        else:
            admin_requests = base_qs

        print("admin requests", admin_requests)


        if 'collection' in self.user_payload["departments"] or "*" in self.user_payload["departments"]:
            admin_requests = ServideskRegistration.objects.filter( 
                request_type__in=self.request_type , 
                
             )
        # print("Admin Requests (Pending):", admin_requests)


        elif 'financial' in self.user_payload["departments"]:
            admin_requests = ServideskRegistration.objects.filter(
                request_type__in=self.request_type 
             ) .exclude(
                                status__in=[ "pending"]
                            )
        elif 'IT' in self.user_payload["departments"]:
            admin_requests = ServideskRegistration.objects.filter(
                request_type__in=self.request_type 
             )  .exclude(
                            status__in=["collection Approve", "pending"]
                        )  

        # elif 142 in self.user_payload["allowed_resource"]:
        #     admin_requests = ServideskRegistration.objects.filter(
        #         request_type__in=self.request_type,
        #         status__in=["pending" , "collection Approve" , "Done" , "financial Approve"]
        #     )
        #     print("Admin Requests (Approved by collection):", admin_requests)
        # elif 2 in self.user_payload["allowed_resource"]:
        #     admin_requests = ServideskRegistration.objects.filter(
        #         request_type__in=self.request_type,
        #         status__in=["pending" , "collection Approve" , "Done" , "financial Approve"]
        #     )



        # filters = {
        #     "pending": "pending",
        #     "done": "DONE",
        #     "rejected": "rejected"
        # }

        # if status_filter in filters:
        #     admin_requests = admin_requests.filter(status=filters[status_filter])
        # if date_filter:
        #     admin_requests = admin_requests.filter(created_at__date=date_filter)

        return admin_requests


    def admin_show_detail(self, pk):
        reg_request = get_object_or_404(ServideskRegistration, pk=pk)
        return reg_request

    def get_request(self, pk):
        return get_object_or_404(ServideskRegistration, pk=pk)

    def approve(self, pk, comments=None):
        reg_request = self.get_request(pk)
        if '*' in self.user_payload["departments"]:
            # Administrator with * access can approve at any level
            if reg_request.status == "pending":
                reg_request.status = "collection Approve"
                reg_request.collection_updated_at = timezone.now()
                reg_request.collection_approver = self.user
            elif reg_request.status == "collection Approve":
                reg_request.status = "financial Approve"
                reg_request.financial_updated_at = timezone.now()
                reg_request.financial_approver = self.user
            elif reg_request.status == "financial Approve":
                reg_request.status = "Done"
                reg_request.approver = self.user
                reg_request.updated_at = timezone.now()
                with connection.cursor() as cursor:
                     cursor.execute("""
                    INSERT INTO erp.delete_collection (SERIAL)
                    VALUES (:clipboard_number)
                """, {
                    'clipboard_number': reg_request.clipboard_number
                })         
        elif 'collection' in self.user_payload["departments"]:
            reg_request.status = "collection Approve"
            reg_request.collection_updated_at = timezone.now()
            reg_request.collection_approver = self.user
        elif 'financial' in self.user_payload["departments"]:
            reg_request.status = "financial Approve"
            reg_request.financial_updated_at = timezone.now()
            reg_request.financial_approver = self.user
            print("reg_request.financial_approver:", reg_request.financial_approver)
        elif 'Risk' in self.user_payload["departments"]:
            reg_request.status = "Done"
            reg_request.approver = self.user
            reg_request.updated_at = timezone.now()
            print("IT")
            with connection.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO erp.delete_collection (SERIAL)
                    VALUES (:clipboard_number)
                """, {
                    'clipboard_number': reg_request.clipboard_number
                })
        if comments:
            reg_request.comments_updated = comments
        reg_request.save()
        return reg_request

    def reject(self, pk, comments=None):
        reg_request = self.get_request(pk)
        if '*' in self.user_payload["departments"]:
            # Administrator with * access can reject at any level
            if reg_request.status == "pending":
                reg_request.status = "collection rejected"
                reg_request.collection_updated_at = timezone.now()
                reg_request.collection_approver = self.user
            elif reg_request.status == "collection Approve":
                reg_request.status = "financial rejected"
                reg_request.financial_updated_at = timezone.now()
                reg_request.financial_approver = self.user
            elif reg_request.status == "financial Approve":
                reg_request.status = "Risk rejected"
                reg_request.approver = self.user
                reg_request.updated_at = timezone.now()
        elif ('collection' in self.user_payload["departments"] ) :
            reg_request.status = "collection rejected"
            reg_request.collection_updated_at = timezone.now()
            reg_request.collection_approver = self.user
        elif ('financial' in self.user_payload["departments"] ) :
            reg_request.status = "financial rejected"
            reg_request.financial_updated_at = timezone.now()
            reg_request.financial_approver = self.user
        elif ('Risk' in self.user_payload["departments"] ) :
            reg_request.status = "Risk rejected"
            reg_request.approver = self.user
            reg_request.updated_at = timezone.now()
        if comments:
            reg_request.comments_updated = comments
        reg_request.save()
        return reg_request

    def collection_approve(self, pk, comments=None):
        reg_request = self.get_request(pk)
        reg_request.status = "collection Approve"
        reg_request.collection_updated_at = timezone.now()
        reg_request.collection_approver = self.user
        if comments:
            reg_request.comments_updated = comments
        reg_request.save()
        return reg_request
    
    def financial_approve(self, pk, comments=None):
        reg_request = self.get_request(pk)
        reg_request.status = "financial Approve"
        reg_request.financial_updated_at = timezone.now()
        reg_request.financial_approver = self.user
        if comments:
            reg_request.comments_updated = comments
        reg_request.save()
        return reg_request
    
    def collection_reject(self, pk, comments=None):
        reg_request = self.get_request(pk)
        reg_request.status = "collection rejected"
        if comments:
            reg_request.comments_updated = comments
        reg_request.collection_updated_at = timezone.now()
        reg_request.collection_approver = self.user
        reg_request.save()
        return reg_request
    
    def financial_reject(self, pk, comments=None):
        reg_request = self.get_request(pk)
        reg_request.status = "financial rejected"
        if comments:
            reg_request.comments_updated = comments
        reg_request.financial_updated_at = timezone.now()
        reg_request.financial_approver = self.user
        reg_request.save()
        return reg_request
    
    def risk_reject(self, pk, comments=None):
        reg_request = self.get_request(pk)
        reg_request.status = "Risk rejected"
        if comments:
            reg_request.comments_updated = comments
        reg_request.updated_at = timezone.now()
        reg_request.approver = self.user
        reg_request.save()
        return reg_request
    
    def delete_clipboard(self, pk, comments=None):
        reg_request = self.get_request(pk)
        reg_request.status = "Done"
        if comments:
            reg_request.comments_updated = comments
        reg_request.updated_at = timezone.now()
        reg_request.approver = self.user
        with connection.cursor() as cursor:
            cursor.execute("""
                    INSERT INTO erp.delete_collection (SERIAL)
                    VALUES (:clipboard_number)
                """, {
                    'clipboard_number': reg_request.clipboard_number
                })        
        reg_request.save()
        return reg_request