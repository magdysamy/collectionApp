from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view
from rest_framework.response import Response
from Auth.utils.Auth_utils import require_authorization
from Auth.utils import ApiResponse
from regiAPP.models import ServideskRegistration
from .Delete_Clipboard_Approval import Request_DeleteClipboardA_dmin
from fraUwApp.models import fraUser
from django.http import HttpResponseForbidden, JsonResponse
from django.core.exceptions import ValidationError
import jwt
import zipfile
import mimetypes
import os
from django.conf import settings
from django.http import HttpResponseForbidden, JsonResponse, HttpResponse
import logging
from .Restriction_Approval import Request_RestrictionAdmin

from datetime import date, datetime, timedelta
from .Edit_status_of_request_form import EditStatusOfRequestForm
from .edit_status_requets import edit_Status_request
from .models import EditStatusOfRequest
import logging
from collectionApp.serializers import DocumentCollectionDeliveryFilterSerializer
from collectionApp.Services.DocumentDeliveryService import DocumentDeliveryService
# from collectionApp.Edit_status_of_request_form import EditStatusOfRequestForm

logger = logging.getLogger(__name__)

# Existing view (already in your code)
@api_view(['GET'])
@require_authorization(resource= "Delete_Collection", actions= ['view'])
def admin_view_delete_clipboard_requests(request):

    print(request.GET)
   # token = request.COOKIES.get('token')
    admin_request_var = Request_DeleteClipboardA_dmin(request)
    # Accept multiple param names from frontend to avoid silent fallbacks
    status_filter_raw = request.GET.get('status_filter') or request.GET.get('status') or ''
    date_filter_raw = request.GET.get('date_filter') or request.GET.get('date') or request.GET.get('created_at') or ''

    # Parse date_filter to a date; default to today when missing/invalid so we do not return all records
    date_filter_raw = (date_filter_raw or '').strip()
    if date_filter_raw:
        try:
            date_obj = datetime.strptime(date_filter_raw, "%Y-%m-%d").date()
        except ValueError:
            date_obj = date.today()
    else:
        date_obj = date.today()

    # Normalize status filter: treat 'all' or empty as None (no status filtering)
    status_filter_raw = (status_filter_raw or "").strip()
    if not status_filter_raw or status_filter_raw.lower() == "all":
        status_param = None
    else:
        status_param = status_filter_raw

    # Call the admin request method without passing the request positional arg
    requests_list = admin_request_var.admin_request_DeleteClipboard(
        status_filter=status_param,
        date_filter=date_obj
    )

    # Convert queryset to list of dictionaries for JSON response
    requests_data = []
    for req in requests_list:
        requests_data.append({
            'id': req.id,
            'requester': req.requester.username if req.requester else 'Unknown',
            'clipboard_number': req.clipboard_number if hasattr(req, 'clipboard_number') else '',
            'clipboard_Date' : req.clipboard_Date.isoformat() if req.clipboard_Date else '',
            'comments': req.comments if req.comments else '',
            'comments_updated': req.comments_updated if req.comments_updated else '',
            'status': req.status,
            'created_at': req.created_at.isoformat() if req.created_at else None,
            'updated_at': req.updated_at.isoformat() if req.updated_at else None,
            'approver': req.approver.username if hasattr(req, 'approver') and req.approver else '',
            'collection_approver': req.collection_approver.username if  req.collection_approver else '',
            'financial_approver': req.financial_approver.username if  req.financial_approver else '',
            'collection_updated_at': req.collection_updated_at.isoformat() if req.collection_updated_at else '',
            'financial_updated_at': req.financial_updated_at.isoformat() if req.financial_updated_at else '',
            'request_type': req.request_type.name if req.request_type else '',
        })
     #   print("Request Data:", requests_data)
    # if token and isinstance(token, dict):
    #     token = {k: v for k, v in token.items() if k != "user_id"}
    # return Response(
    #     {
    #         "data": requests_data,
    #         "Token": token
    #     },
    #     status=200
    # )
    #print("request user payload", request.user_payload)
    return ApiResponse.api_response("Success",data=requests_data,Token=request.user_payload )


# NEW VIEW: Get single request details
@api_view(['GET'])
@require_authorization(resource= "Delete_Collection", actions= ['view'])

def admin_view_delete_clipboard_detail(request, pk):
    print("Admin View Detail")

    # نمرر الـ request للكلاس مباشرة
    admin_request_var = Request_DeleteClipboardA_dmin(request)

    try:
        reg_request = admin_request_var.admin_show_detail(pk)

        if not reg_request:
            return ApiResponse.api_response("Error", message="Request not found", Token=request.user_payload)

        request_data = {
            'id': reg_request.id,
            'requester': reg_request.requester.username if reg_request.requester else 'Unknown',
            'clipboard_number': reg_request.clipboard_number if hasattr(reg_request, 'clipboard_number') else '',
            'clipboard_Date' : reg_request.clipboard_Date.isoformat() if reg_request.clipboard_Date else '',
            'comments': reg_request.comments if reg_request.comments else '',
            'comments_updated': reg_request.comments_updated if reg_request.comments_updated else '',
            'status': reg_request.status,
            'created_at': reg_request.created_at.isoformat() if reg_request.created_at else None,
            'updated_at': reg_request.updated_at.isoformat() if reg_request.updated_at else None,
            'approver': reg_request.approver.username if hasattr(reg_request, 'approver') and reg_request.approver else '',
            'collection_approver': reg_request.collection_approver.username if  reg_request.collection_approver else '',
            'financial_approver': reg_request.financial_approver.username if  reg_request.financial_approver else '',
            'collection_updated_at': reg_request.collection_updated_at.isoformat() if reg_request.collection_updated_at else '',
            'financial_updated_at': reg_request.financial_updated_at.isoformat() if reg_request.financial_updated_at else '',
            'request_type': reg_request.request_type.name if reg_request.request_type else '',
        }
       # print("Requester:", reg_request.requester)
       # print("Token:", request.user_payload)

        return ApiResponse.api_response("Success", data=request_data, Token=request.user_payload)
    except Exception as e:
        return ApiResponse.api_response("Error", message=str(e), Token=request.user_payload)



# NEW VIEW: Update request (approve/reject/done)
@api_view(['POST'])
@require_authorization(resource= "Delete_Collection", actions= ['view'])
def update_delete_clipboard_request(request, pk):
    
   # token = request.COOKIES.get('token')
    admin_request_var = Request_DeleteClipboardA_dmin(request)
    
    # Initialize user context
    #admin_request_var.user = fraUser.getUserByJwt(request.user_payload)
    
    action = request.data.get('action')
    comments = request.data.get('comments_updated', '')
    
    try:
        # if action == 'approve':
        #     updated_request = admin_request_var.approve(pk, comments)
        #     #updated_request.status = "Approved by collection"
        #     message_alert = "Request approved successfully"
        if action == 'reject':
            updated_request = admin_request_var.reject(pk, comments)
            #updated_request.status = "Rejected"
            message_alert = "Request rejected successfully"
        elif action == 'Done' or action == 'approve':
            # For "done" action, use approve method which checks department
            updated_request = admin_request_var.approve(pk, comments)
            
           # updated_request.status = "Done"
            message_alert = "Request marked as done successfully"
        elif action == 'collection rejected':
            updated_request = admin_request_var.collection_reject(pk, comments)
            message_alert = "Request marked as collection rejected successfully"
        elif action == 'financial rejected':
            updated_request = admin_request_var.financial_reject(pk, comments)
            message_alert = "Request marked as financial rejected successfully"
        elif action == 'Risk rejected':
            updated_request = admin_request_var.risk_reject(pk, comments)
            message_alert = "Request marked as risk rejected successfully"
        elif action == 'collection Approve':
                updated_request = admin_request_var.collection_approve(pk, comments)
        elif action == 'financial Approve':
                updated_request = admin_request_var.financial_approve(pk, comments)
        elif action == 'Delete Clipboard':
                updated_request = admin_request_var.delete_clipboard(pk, comments)
                message_alert = "Request marked as deleted successfully"
        
        # Serialize updated_request without calling the admin_request_var instance
        request_data = {
            'id': updated_request.id,
            'requester': getattr(getattr(updated_request, 'requester', None), 'username', 'Unknown'),
            'clipboard_number': getattr(updated_request, 'clipboard_number', ''),
            'clipboard_Date': getattr(updated_request, 'clipboard_Date', None).isoformat() if getattr(updated_request, 'clipboard_Date', None) else '',
            'comments': getattr(updated_request, 'comments', '') or '',
            'comments_updated': getattr(updated_request, 'comments_updated', '') or '',
            'status': getattr(updated_request, 'status', ''),
            'created_at': getattr(updated_request, 'created_at', None).isoformat() if getattr(updated_request, 'created_at', None) else None,
            'updated_at': getattr(updated_request, 'updated_at', None).isoformat() if getattr(updated_request, 'updated_at', None) else None,
            'approver': getattr(getattr(updated_request, 'approver', None), 'username', '') or '',
            'collection_approver': getattr(getattr(updated_request, 'collection_approver', None), 'username', '') or '',
            'financial_approver': getattr(getattr(updated_request, 'financial_approver', None), 'username', '') or '',
            'collection_updated_at': getattr(updated_request, 'collection_updated_at', None).isoformat() if getattr(updated_request, 'collection_updated_at', None) else '',
            'financial_updated_at': getattr(updated_request, 'financial_updated_at', None).isoformat() if getattr(updated_request, 'financial_updated_at', None) else '',
            'request_type': getattr(getattr(updated_request, 'request_type', None), 'name', '') or '',
        }

        return ApiResponse.api_response(message_alert, data=request_data, Token=request.user_payload)
    except Exception as e:
        return ApiResponse.api_response(f"Error: {str(e)}", data=None, success=False, Token=request.user_payload, status_code=500)




# ======================== API VIEWS restriction========================
@api_view(['GET'])
@require_authorization(resource= "restrictions", actions= ['view'])
 
def admin_view_restriction_requests(request):
    user_payload = getattr(request, "user_payload", {}) or {}
    admin_request_var = Request_RestrictionAdmin(request)
    status_filter = request.GET.get('status', '').strip()
    start_date_raw = request.GET.get('start_date', '').strip()
    end_date_raw = request.GET.get('end_date', '').strip()

    # Compute current-month boundaries used as the default date range
    today = date.today()
    first_of_month = today.replace(day=1)
    # Last day of month: go to first of next month then subtract one day
    if today.month == 12:
        last_of_month = today.replace(year=today.year + 1, month=1, day=1) - timedelta(days=1)
    else:
        last_of_month = today.replace(month=today.month + 1, day=1) - timedelta(days=1)

    # Parse YYYY-MM-DD into date objects; default to current-month range when missing/invalid
    try:
        start_date = datetime.strptime(start_date_raw, "%Y-%m-%d").date() if start_date_raw else first_of_month
    except ValueError:
        start_date = first_of_month

    try:
        end_date = datetime.strptime(end_date_raw, "%Y-%m-%d").date() if end_date_raw else last_of_month
    except ValueError:
        end_date = last_of_month

    try:
        requests_list = admin_request_var.admin_request_Restriction(
            status_filter=status_filter,
            start_date=start_date,
            end_date=end_date
        ) or []
    except Exception as e:
        logger.exception("Error fetching restriction requests: %s", e)
        return ApiResponse.api_response("Error", message="Internal server error", Token=user_payload, status_code=500)

    requests_data = []
    for req in requests_list:
        requests_data.append({
            'id': req.id,
            'requester': req.requester.username if getattr(req, 'requester', None) else 'Unknown',
            'collection_number': getattr(req, 'collection_number', ''),
            'clipboard_Date': req.clipboard_Date.isoformat() if getattr(req, 'clipboard_Date', None) else '',
            'comments': getattr(req, 'comments', '') or '',
            'comments_updated': getattr(req, 'comments_updated', '') or '',
            'status': getattr(req, 'status', ''),
            'created_at': getattr(req, 'created_at', None).isoformat() if getattr(req, 'created_at', None) else None,
            'updated_at': getattr(req, 'updated_at', None).isoformat() if getattr(req, 'updated_at', None) else None,
            'approver': getattr(getattr(req, 'approver', None), 'username', '') or '',
            'collection_approver': getattr(getattr(req, 'collection_approver', None), 'username', '') or '',
            'reviewers_approver': getattr(getattr(req, 'reviewers_approver', None), 'username', '') or '',
            'collection_updated_at': getattr(req, 'collection_updated_at', None).isoformat() if getattr(req, 'collection_updated_at', None) else '',
            'reviewers_updated_at': getattr(req, 'reviewers_updated_at', None).isoformat() if getattr(req, 'reviewers_updated_at', None) else '',
            'risk_approver': getattr(getattr(req, 'risk_approver', None), 'username', '') or '',
            'risk_updated_at': getattr(req, 'risk_updated_at', None).isoformat() if getattr(req, 'risk_updated_at', None) else '',
            'commission_type': getattr(req, 'commission_type', ''),
            'amount_before_tax': getattr(req, 'amount_before_tax', ''),
            'Restriction_number': getattr(req, 'Restriction_number', ''),
            'tax_value': getattr(req, 'tax_value', ''),
            'cost_center': getattr(req, 'cost_center', ''),  # Add Cost Center
            'cost_Name': getattr(req, 'cost_Name', ''),  # Add Cost Center Name
            'SEGMENT_CODE_REST': getattr(req, 'SEGMENT_CODE_REST', '') or '',
            'CURRENCY': getattr(req, 'CURRENCY', '') or '',
            'Agent_name': getattr(req, 'Agent_name', '') or '',
            'AGENT_CODE': getattr(req, 'AGENT_CODE', '') or '',
           


        })

    return ApiResponse.api_response("Success", data=requests_data, Token=user_payload)


@api_view(['GET'])
@require_authorization(resource= "restrictions", actions= ['view'])
def admin_view_restriction_detail(request, pk):
    user_payload = getattr(request, "user_payload", {}) or {}
    admin_request_var = Request_RestrictionAdmin(request)
    try:
        reg_request = admin_request_var.admin_show_detail(pk)
        if not reg_request:
            return ApiResponse.api_response("Error", message="Request not found", Token=user_payload, status_code=404)

        request_data = {
            'id': reg_request.id,
            'requester': getattr(getattr(reg_request, 'requester', None), 'username', 'Unknown'),
            'collection_number': getattr(reg_request, 'collection_number', ''),
            'clipboard_Date': getattr(reg_request, 'clipboard_Date', None).isoformat() if getattr(reg_request, 'clipboard_Date', None) else '',
            'comments': getattr(reg_request, 'comments', '') or '',
            'comments_updated': getattr(reg_request, 'comments_updated', '') or '',
            'status': getattr(reg_request, 'status', ''),
            'created_at': getattr(reg_request, 'created_at', None).isoformat() if getattr(reg_request, 'created_at', None) else None,
            'updated_at': getattr(reg_request, 'updated_at', None).isoformat() if getattr(reg_request, 'updated_at', None) else None,
            'approver': getattr(getattr(reg_request, 'approver', None), 'username', '') or '',
            'collection_approver': getattr(getattr(reg_request, 'collection_approver', None), 'username', '') or '',
            'reviewers_approver': getattr(getattr(reg_request, 'reviewers_approver', None), 'username', '') or '',
            'collection_updated_at': getattr(reg_request, 'collection_updated_at', None).isoformat() if getattr(reg_request, 'collection_updated_at', None) else '',
            'reviewers_updated_at': getattr(reg_request, 'reviewers_updated_at', None).isoformat() if getattr(reg_request, 'reviewers_updated_at', None) else '',
            'risk_approver': getattr(getattr(reg_request, 'risk_approver', None), 'username', '') or '',
            'risk_updated_at': getattr(reg_request, 'risk_updated_at', None).isoformat() if getattr(reg_request, 'risk_updated_at', None) else '',
            'commission_type': getattr(reg_request, 'commission_type', ''),
            'amount_before_tax': getattr(reg_request, 'amount_before_tax', ''),
            'Restriction_number': getattr(reg_request, 'Restriction_number', ''),
            'tax_value': getattr(reg_request, 'tax_value', ''),
            'excel_interest_path': reg_request.excel_interest_path.url if hasattr(reg_request, 'excel_interest_path') and reg_request.excel_interest_path else '',  # Add Excel path
            'cost_center': getattr(reg_request, 'cost_center', ''),  # Add Cost Center
            'cost_Name': getattr(reg_request, 'cost_Name', '') or '',
            'SEGMENT_CODE_REST':getattr(reg_request, 'SEGMENT_CODE_REST', '') or '',
            'CURRENCY':getattr(reg_request, 'CURRENCY', '') or '',
            'Agent_name':getattr(reg_request, 'Agent_name', '') or '',
            'AGENT_CODE':getattr(reg_request, 'AGENT_CODE', '') or '',
            'zip_contents': [],
        }

        if reg_request.excel_interest_path and reg_request.excel_interest_path.name.lower().endswith('.zip'):
            try:
                with zipfile.ZipFile(reg_request.excel_interest_path.path, 'r') as zip_ref:
                    request_data['zip_contents'] = zip_ref.namelist()
            except Exception as e:
                logger.warning(f"Could not read zip contents for request {pk}: {e}")

        return ApiResponse.api_response("Success", data=request_data, Token=user_payload)
    except Exception as e:
        logger.exception("Error in admin_view_restriction_detail: %s", e)
        return ApiResponse.api_response("Error", message="Internal server error", Token=user_payload, status_code=500)


@api_view(['POST'])
@require_authorization(resource= "restrictions", actions= ['view'])
def update_restriction_request(request, pk):
    user_payload = getattr(request, "user_payload", {}) or {}

    if not request.data:
        return ApiResponse.api_response("Error", message="No data provided for update", Token=user_payload, status_code=400)

    action = request.data.get('action')
    comments = request.data.get('comments_updated', '')

    if not action:
        return ApiResponse.api_response("Error", message="Invalid action provided", Token=user_payload, status_code=400)

    admin_request_var = Request_RestrictionAdmin(request)

    try:
        if action == 'reject':
            updated_request = admin_request_var.reject(pk, comments)
            message_alert = "Request rejected successfully"
        elif action in ['Done', 'approve']:
            updated_request = admin_request_var.approve(pk, comments)
            message_alert = f"Request {action.lower()}d successfully"
        elif action in ['risk_approve', 'risk_reviewers']:
            updated_request = getattr(admin_request_var, 'risk_approve', admin_request_var.approve)(pk, comments)
            message_alert = "Request approved by last reviewers successfully"
        else:
            return ApiResponse.api_response("Error", message="Invalid action provided", Token=user_payload, status_code=400)

        request_data = admin_request_var.serialize_request(updated_request)
        return ApiResponse.api_response(message_alert, data=request_data, Token=user_payload)
    except ValidationError as ve:
        # Handle validation errors (e.g., duplicate segment code)
        error_msg = str(ve.message) if hasattr(ve, 'message') else str(ve)
        logger.warning(f"Validation error in update_restriction_request: {error_msg}")
        return ApiResponse.api_response("Error", message=error_msg, Token=user_payload, status_code=400)
    except Exception as e:
        logger.exception("Error updating restriction request: %s", e)
        return ApiResponse.api_response("Error", message="Internal server error", Token=user_payload, status_code=500)
######################    EDIT STATUS OF REQUEST FORM #####################
@api_view(['POST'])
@require_authorization(resource="Delete_Collection", actions=['view'])
def edit_status_of_request_form(request, pk):
    token = request.COOKIES.get('token')
    user_jwt_payload = request.user_payload

    request_id = request.data.get("request_id", pk)

    requester = fraUser.getUserByJwt(user_jwt_payload)
    if not requester:
        return ApiResponse.api_response(
            "Failed",
            data={"error": "User not logged in or session expired"},
            success=False,
            Token=request.user_payload
        )

    form_data = request.data.copy()
    if 'comments_updated' not in form_data or not form_data.get('comments_updated'):
        form_data['comments_updated'] = form_data.get('comments', '')

    form = EditStatusOfRequestForm(form_data)
    try:
        if form.is_valid():
            requests_class = edit_Status_request(token)
            requests_data = requests_class.create_requests_edit_status(
                form,
                request,
                request_type_name="Edit_Status",
                request_id=request_id
            )
            if requests_data:
                return ApiResponse.api_response("Success", data=requests_data, Token=request.user_payload)
            else:
                # Helper returned falsy despite valid form — likely a server-side save error or missing user
                return ApiResponse.api_response(message="Failed to create edit status request (server error)", data=None, success=False, status_code=500, Token=request.user_payload)

        # If form is invalid or helper returned falsy without exception, return structured error
        return ApiResponse.api_response(message=form.errors or "Failed to create edit status request", data=None, success=False, Token=request.user_payload)
    except Exception as e:
        # Catch unexpected errors and return JSON response instead of allowing a 500 HTML traceback
        # Return structured JSON error correctly (avoid duplicate 'message' kwarg)
        return ApiResponse.api_response(message=str(e), data=None, success=False, status_code=500, Token=request.user_payload)

@api_view(['GET'])
@require_authorization(resource= "Delete_Collection", actions= ['view'])
def edit_status_of_request_form_get(request, pk=None):
    # Return all EditStatusOfRequest entries (most recent first).
    # Using `.get()` caused MultipleObjectsReturned if more than one row exists.
    # Serialize the queryset into a list of dicts and return it to the frontend.
    try:
        qs = EditStatusOfRequest.objects.order_by('-id').all()
        results = []
        for obj in qs:
            results.append({
                'id': obj.id,
                'request_id': getattr(obj, 'request_id', None),
                'comments': getattr(obj, 'comments', ''),
                'comments_updated': getattr(obj, 'comments_updated', ''),
                'created_at': obj.created_at.isoformat() if getattr(obj, 'created_at', None) else None,
                'updated_at': obj.updated_at.isoformat() if getattr(obj, 'updated_at', None) else None,
            })

        return ApiResponse.api_response("Success", data=results, Token=request.user_payload)
    except Exception as e:
        return ApiResponse.api_response("Error", message=str(e), data=None, success=False, status_code=500, Token=request.user_payload)
    


@api_view(['GET'])
@require_authorization(resource= "Delete_Collection", actions= ['view'])
def VALIDATION(request, clipboard_number=None):
    # Use the clipboard_number from URL path parameter
    clipbord_number = clipboard_number if clipboard_number else request.GET.get('clipbord_number', '').strip()
    if not clipbord_number:
        return ApiResponse.api_response(
            "Clipboard number is required for validation.",
            success=False,
            status_code=400,
            Token=request.user_payload
        )
    try:
        query = (
            "SELECT  POL_SETL.POL_NO, pol_setl.agt_type, "
            "POL_SETL.NET_AMOUNT NET_AMOUNT, "
            "POL_SETL.NET_COLLECTED_AMOUNT NET_COLLECTED_AMOUNT "
            "FROM ("
            "Select  "
            "pol.AGENT_TYPE agt_type, POL.SEGMENT_CODE POL_NO, "
            "POL.GROSS_PREMIUM_LC NET_AMOUNT, "
            "ROUND(((POL.GROSS_PREMIUM_LC * ((3 - 2 * DETL.DR_CR) * NVL((SELECT SUM(C.AMOUNT_LC) "
            "FROM IGENERAL.FGL_NETTINGS C "
            "WHERE C.IS_DELETED = 0 "
            "AND (C.FGL_TRN_ID = DETL.FGL_TRN_ID OR C.FGL_TRN_ID2 = DETL.FGL_TRN_ID) AND C.FGL_TRD_SERIAL = DETL.SERIAL AND DETL.DR_CR = 1),0))) / POL.NET_PREMIUM_LC),2) NET_COLLECTED_AMOUNT "
            "From IGENERAL.Gpd_Policies Pol, IGENERAL.Gpd_Installments Ins, IGENERAL.Gpd_Ins_Shares Shar, IGENERAL.Gpd_Vouchers Vou, "
            "IGENERAL.fgl_transactions FGL, IGENERAL.fgl_trans_details DETL, IGENERAL.FCS_CUSTOMERS CST, IGENERAL.GST_CLASSES LOB, "
            "IGENERAL.CRG_BRANCHES BR "
            "WHERE POL.ID=INS.GPD_PLC_ID "
            "AND INS.ID=SHAR.GPD_INS_ID "
            "AND INS.ID=vou.gpd_ins_id "
            "AND SHAR.ROLE_TYPE IN (1,2) "
            "AND VOU.FGL_TRN_ID=FGL.ID "
            "AND FGL.ID=DETL.FGL_TRN_id "
            "AND shar.fcs_cst_id=DETL.FCS_CST_ID "
            "AND LOB.ID = pol.GST_CLS_ID "
            "And Br.Id = Pol.Crg_Brn_Id "
            "AND CST.ID = pol.FCS_CST_ID "
            "AND FGL.FCR_TRT_CODE IN (6, 7) "
            "And Fgl.Is_Deleted = 0 "
            "AND FGL.ID IN (SELECT COL_DT.FGL_TRN_ID FROM ERP.fcm_col_details COL_DT WHERE COL_DT.FCM_COL_ID IN (SELECT COL.ID FROM erp.FCM_COLLECTION COL WHERE COL.SERIAL = :value)) "
            "AND FGL.SOURCE = 'GPD' "
            "AND FGL.NOTES NOT LIKE '%%Agent Commission%%') POL_SETL"
        )
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute(query, {'value': clipbord_number})
            rows = cursor.fetchall()

        que = """
                SELECT COL.STATUS_DATE , (SELECT col_py.SERIAL FROM erp.FCM_COLLECTION col_py WHERE col_py.FCM_COL_ID = COL.ID ) Exchange  FROM erp.FCM_COLLECTION COL
                WHERE COL.serial = :NUM"""  
        with connection.cursor() as cursor:
            cursor.execute(que , {'NUM': clipbord_number})
            rows2 = cursor.fetchall()
        # Check if we have data
        if not rows:
            return ApiResponse.api_response("No clipboard data found", success=False, Token=request.user_payload)
        if not rows2:
            return ApiResponse.api_response("No collection data found", success=False, Token=request.user_payload)
        # Extract data from tuple rows (fetchall returns list of tuples)
        net_amount = rows[0][2]
        net_collected_amount = rows[0][3]
        agt_type = rows[0][1]
        collection_date = rows2[0][0]
        clipboard_serial = rows2[0][1]
        # Determine payment status and department
        if net_amount != net_collected_amount and agt_type != 1:
            return ApiResponse.api_response("get info for " + clipbord_number, data={
                "payment_status": "سداد جزئي",
                "department": "انتاج",
                "collection_date": collection_date,
                "clipboard_serial": clipboard_serial
            }, Token=request.user_payload)
        elif net_amount != net_collected_amount and agt_type == 1:
            return ApiResponse.api_response("get info for " + clipbord_number, data={
                "payment_status": "سداد جزئي",
                "department": "ادارة",
                "collection_date": collection_date,
                "clipboard_serial": clipboard_serial
            }, Token=request.user_payload)
        elif net_amount == net_collected_amount and agt_type != 1:
            return ApiResponse.api_response("get info for " + clipbord_number, data={
                "payment_status": "سداد كلي",
                "department": "انتاج",
                "collection_date": collection_date,
                "clipboard_serial": clipboard_serial
            }, Token=request.user_payload)
        elif net_amount == net_collected_amount and agt_type == 1:
            return ApiResponse.api_response("get info for " + clipbord_number, data={
                "payment_status": "سداد كلي",
                "department": "ادارة",
                "collection_date": collection_date,
                "clipboard_serial": clipboard_serial
            }, Token=request.user_payload)
        else:
            return ApiResponse.api_response("Unable to determine validation status", success=False, Token=request.user_payload)
    except Exception as e:
        logger = logging.getLogger(__name__)
        logger.error(f"VALIDATION endpoint error: {str(e)}")
        # For debugging, include the error message in the response (remove in production)
        return ApiResponse.api_response(
            f"An error occurred while validating clipboard data: {str(e)}",
            success=False,
            status_code=500,
            Token=request.user_payload
        )


     

# @api_view([ 'POST'])
# @require_authorization(resource= "Delete_Collection", actions= ['view'])
# def edit_status_of_request_form(request, pk):
#     form = EditStatusOfRequestForm(request.POST)
#     if form.is_valid():
#         # Process the valid form data
#         # You can access the cleaned data using form.cleaned_data
#         return ApiResponse.api_response("Success", data=form.cleaned_data, Token=request.user_payload)
#     return ApiResponse.api_response("Error", message=form.errors, Token=request.user_payload)
@api_view(['GET'])
@require_authorization(resource="restrictions", actions=['view'])
def download_zip_file_content(request):
    pk = request.GET.get('policy_request_pk')
    file_name = request.GET.get('file_name')
    user_payload = getattr(request, "user_payload", {}) or {}

    if not pk or not file_name:
        return ApiResponse.api_response("Error", message="policy_request_pk and file_name are required", status_code=400, Token=user_payload)

    admin_request_var = Request_RestrictionAdmin(request)
    try:
        reg_request = admin_request_var.admin_show_detail(pk)
        if not reg_request:
            return ApiResponse.api_response("Error", message="Request not found", status_code=404, Token=user_payload)

        if not reg_request.excel_interest_path or not reg_request.excel_interest_path.name.lower().endswith('.zip'):
            return ApiResponse.api_response("Error", message="Not a zip file", status_code=400, Token=user_payload)

        with zipfile.ZipFile(reg_request.excel_interest_path.path, 'r') as zip_ref:
            if file_name not in zip_ref.namelist():
                return ApiResponse.api_response("Error", message="File not found in zip", status_code=404, Token=user_payload)

            with zip_ref.open(file_name) as file_in_zip:
                content = file_in_zip.read()

        response = HttpResponse(content, content_type=mimetypes.guess_type(file_name)[0] or 'application/octet-stream')
        response['Content-Disposition'] = f'attachment; filename="{file_name}"'
        return response

    except Exception as e:
        logger.exception("Error in download_zip_file_content: %s", e)
        return ApiResponse.api_response("Error", message=str(e), status_code=500, Token=user_payload)
@api_view(['GET'])
@require_authorization(resource='Policies Operations',actions='request')
def get_document_collection_delivery(request):
    user_payload = getattr(request, "user_payload", {}) or {}

    try:
        user = fraUser.getUserByJwt(user_payload)
        if not user:
            return ApiResponse.api_response(
                "User not found or session expired",
                data=None,
                success=False,
                status_code=401,
                Token=user_payload
            )

        filter_serializer = DocumentCollectionDeliveryFilterSerializer(
            data=request.GET
        )

        if not filter_serializer.is_valid():
            return ApiResponse.api_response(
                "Invalid filters",
                data=filter_serializer.errors,
                success=False,
                status_code=400,
                Token=user_payload
            )

        result = DocumentDeliveryService.get_documents(
            user=user,
            filters=filter_serializer.validated_data
        )

        return ApiResponse.api_response(
            result["message"],
            data=result["data"],
            success=result["success"],
            status_code=200 if result["success"] else 400,
            Token=user_payload
        )

    except Exception as e:
        logger.exception("Error in get_document_collection_delivery: %s", e)
        return ApiResponse.api_response(
            "Internal server error",
            data=None,
            success=False,
            status_code=500,
            Token=user_payload
        )