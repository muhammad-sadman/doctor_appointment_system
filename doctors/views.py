from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.contrib import messages
from .models import Doctor, Availability, Appointment


def doctor_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not hasattr(request.user, 'doctor_profile'):
            raise PermissionDenied
        return view_func(request, *args, **kwargs)
    return login_required(wrapper)


@doctor_required
def doctor_dashboard(request):
    doctor = request.user.doctor_profile
    appointments = Appointment.objects.filter(doctor=doctor).select_related('patient', 'slot').order_by('-slot__date')
    pending_count   = appointments.filter(status='Pending').count()
    accepted_count  = appointments.filter(status='Accepted').count()
    completed_count = appointments.filter(status='Completed').count()
    return render(request, 'doctors/dashboard.html', {
        'doctor': doctor,
        'appointments': appointments,
        'pending_count': pending_count,
        'accepted_count': accepted_count,
        'completed_count': completed_count,
    })


@doctor_required
def update_doctor_profile(request):
    doctor = request.user.doctor_profile
    if request.method == 'POST':
        doctor.speciality         = request.POST.get('speciality', doctor.speciality)
        doctor.bio                = request.POST.get('bio', doctor.bio)
        doctor.fee                = request.POST.get('fee', doctor.fee)
        doctor.treated_symptoms   = request.POST.get('treated_symptoms', doctor.treated_symptoms)
        doctor.experience_years   = request.POST.get('experience_years', doctor.experience_years)
        request.user.first_name   = request.POST.get('first_name', '')
        request.user.last_name    = request.POST.get('last_name', '')
        request.user.save()
        doctor.save()
        messages.success(request, "Profile updated.")
        return redirect('doctor_dashboard')
    return render(request, 'doctors/update_profile.html', {'doctor': doctor})


@doctor_required
def add_availability(request):
    doctor = request.user.doctor_profile
    if request.method == 'POST':
        date       = request.POST.get('date')
        start_time = request.POST.get('start_time')
        if date and start_time:
            Availability.objects.get_or_create(doctor=doctor, date=date, start_time=start_time)
            messages.success(request, "Time slot added.")
        return redirect('add_availability')
    slots = Availability.objects.filter(doctor=doctor).order_by('date', 'start_time')
    return render(request, 'doctors/add_availability.html', {'slots': slots})


@doctor_required
def manage_appointments(request):
    doctor = request.user.doctor_profile
    appointments = Appointment.objects.filter(doctor=doctor).select_related('patient', 'slot').order_by('slot__date')
    return render(request, 'doctors/manage_appointments.html', {'appointments': appointments})


@doctor_required
def update_appointment_status(request, appt_id):
    doctor = request.user.doctor_profile
    appt = get_object_or_404(Appointment, id=appt_id, doctor=doctor)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in ['Pending', 'Accepted', 'Rejected', 'Completed']:
            appt.status = new_status
            appt.is_completed = (new_status == 'Completed')
            appt.save()
            messages.success(request, f"Appointment status updated to {new_status}.")
    return redirect('manage_appointments')


@doctor_required
def view_patient(request, appt_id):
    doctor = request.user.doctor_profile
    appt = get_object_or_404(Appointment, id=appt_id, doctor=doctor)
    return render(request, 'doctors/patient_info.html', {'appt': appt})
