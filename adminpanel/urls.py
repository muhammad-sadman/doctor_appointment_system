from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('users/', views.manage_users, name='manage_users'),
    path('doctors/', views.manage_doctors, name='manage_doctors'),
    path('appointments/', views.all_appointments, name='all_appointments'),
    path('appointments/<int:appt_id>/status/', views.update_appointment_status, name='admin_update_appt_status'),
    path('health-tips/', views.manage_health_tips, name='manage_health_tips'),
    path('health-tips/<int:tip_id>/delete/', views.delete_health_tip, name='delete_health_tip'),
]
