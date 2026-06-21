from django.urls import path
from . import views,Reports

urlpatterns = [
  path('admin_view_delete_clipboard_requests/', views.admin_view_delete_clipboard_requests , name  = 'admin_view_delete_clipboard_requests'),
  path('admin_view_delete_clipboard_detail/<int:pk>/', views.admin_view_delete_clipboard_detail, name='admin_view_detail'),
  path('update_delete_clipboard_request/<int:pk>/', views.update_delete_clipboard_request, name='update_request'),
  # path('edit_status_of_request_form/', views.edit_status_of_request_form, name='edit_status_of_request_form'),
    path('edit_status_of_request_form/<int:pk>/', views.edit_status_of_request_form, name='edit_status_of_request_form'),
  path('edit_status_of_request_form_get/', views.edit_status_of_request_form_get, name='edit_status_of_request_list'),
  path('validation/<str:clipboard_number>/', views.VALIDATION, name='clipboard_validation'),

   # Restriction endpoints
    path('admin_view_restriction_requests/', views.admin_view_restriction_requests, name='admin_view_restriction_requests'),
    path('admin_view_restriction_detail/<int:pk>/', views.admin_view_restriction_detail, name='admin_view_restriction_detail'),
    path('update_restriction_request/<int:pk>/', views.update_restriction_request, name='update_restriction_request'),
    path('download_zip_file_content/', views.download_zip_file_content, name='download_zip_file_content'),
    # Reports API endpoint
    path('reports/', Reports.reports_api, name='reports_api'),
    path(
    'get_document_collection_delivery/',
    views.get_document_collection_delivery,
    name='get_document_collection_delivery'
),
]
