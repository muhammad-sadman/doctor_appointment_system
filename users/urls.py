from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_patient, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.patient_dashboard, name='patient_dashboard'),
    path('profile/', views.update_profile, name='update_profile'),
    path('doctors/', views.list_doctors, name='list_doctors'),
    path('doctors/<int:doctor_id>/', views.doctor_profile, name='doctor_profile'),
    path('doctors/<int:doctor_id>/slots/', views.view_slots, name='view_slots'),
    path('doctors/<int:doctor_id>/review/', views.leave_review, name='leave_review'),
    path('book/<int:slot_id>/', views.book_appointment, name='book_appointment'),
    path('appointments/history/', views.appointment_history, name='appointment_history'),
    path('symptom-checker/', views.symptom_checker, name='symptom_checker'),
    path('health-tips/', views.health_tips, name='health_tips'),
    path('symptom-checker/', views.symptom_checker, name='symptom_checker'),
    path('reviews/', views.reviews, name='reviews'),
    path('password-reset/', views.custom_password_reset_view, name='password_reset'),
    path('password-reset/done/', views.custom_password_reset_done_view, name='password_reset_done'),
    
    path('password-reset-confirm/<uidb64>/<token>/', 
         auth_views.PasswordResetConfirmView.as_view(template_name='registration/password_reset_confirm.html'), 
         name='password_reset_confirm'),

    path('password-reset-complete/', 
         auth_views.PasswordResetCompleteView.as_view(template_name='registration/password_reset_complete.html'), 
         name='password_reset_complete'),

]
