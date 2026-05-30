from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.doctor_dashboard, name='doctor_dashboard'),
    path('profile/update/', views.update_doctor_profile, name='update_doctor_profile'),
    path('availability/', views.add_availability, name='add_availability'),
    path('appointments/', views.manage_appointments, name='manage_appointments'),
    path('appointments/<int:appt_id>/status/', views.update_appointment_status, name='doctor_update_appt_status'),
    path('appointments/<int:appt_id>/patient/', views.view_patient, name='view_patient'),
]
