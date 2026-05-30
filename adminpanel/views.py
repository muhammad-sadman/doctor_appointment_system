from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.contrib import messages
from doctors.models import Doctor, Appointment
from .models import HealthTip


def admin_required(view_func):
    return login_required(user_passes_test(lambda u: u.is_superuser)(view_func))


@login_required
@user_passes_test(lambda u: u.is_superuser)
def admin_dashboard(request):
    total_users    = User.objects.filter(is_superuser=False, doctor_profile=None).count()
    total_doctors  = Doctor.objects.count()
    total_appts    = Appointment.objects.count()
    pending_appts  = Appointment.objects.filter(status='Pending').count()
    recent_appts   = Appointment.objects.select_related('patient', 'doctor__user', 'slot').order_by('-created_at')[:10]
    return render(request, 'adminpanel/dashboard.html', {
        'total_users': total_users,
        'total_doctors': total_doctors,
        'total_appts': total_appts,
        'pending_appts': pending_appts,
        'recent_appts': recent_appts,
    })


@login_required
@user_passes_test(lambda u: u.is_superuser)
def manage_users(request):
    users = User.objects.filter(is_superuser=False).exclude(doctor_profile__isnull=False)
    return render(request, 'adminpanel/manage_users.html', {'users': users})


@login_required
@user_passes_test(lambda u: u.is_superuser)
def manage_doctors(request):
    doctors = Doctor.objects.select_related('user').all()
    return render(request, 'adminpanel/manage_doctors.html', {'doctors': doctors})


@login_required
@user_passes_test(lambda u: u.is_superuser)
def all_appointments(request):
    appointments = Appointment.objects.select_related('patient', 'doctor__user', 'slot').order_by('-created_at')
    return render(request, 'adminpanel/all_appointments.html', {'appointments': appointments})


@login_required
@user_passes_test(lambda u: u.is_superuser)
def update_appointment_status(request, appt_id):
    appt = get_object_or_404(Appointment, id=appt_id)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in ['Pending', 'Accepted', 'Rejected', 'Completed']:
            appt.status = new_status
            appt.is_completed = (new_status == 'Completed')
            appt.save()
            messages.success(request, "Appointment updated.")
    return redirect('all_appointments')


@login_required
@user_passes_test(lambda u: u.is_superuser)
def manage_health_tips(request):
    if request.method == 'POST':
        title    = request.POST.get('title', '').strip()
        content  = request.POST.get('content', '').strip()
        category = request.POST.get('category', '').strip()
        if title and content:
            HealthTip.objects.create(title=title, content=content, category=category)
            messages.success(request, "Health tip added.")
        return redirect('manage_health_tips')
    tips = HealthTip.objects.order_by('-posted_at')
    return render(request, 'adminpanel/health_tips.html', {'tips': tips})


@login_required
@user_passes_test(lambda u: u.is_superuser)
def delete_health_tip(request, tip_id):
    tip = get_object_or_404(HealthTip, id=tip_id)
    tip.delete()
    messages.success(request, "Health tip deleted.")
    return redirect('manage_health_tips')
