from django.contrib.auth.models import User
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from .models import PatientProfile
from doctors.models import Doctor, Availability, Appointment
from appointments.models import Review
from adminpanel.models import HealthTip
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.contrib import messages
from doctors.models import Doctor
from appointments.models import Review
from django.shortcuts import render, redirect
from django.contrib.auth.forms import PasswordResetForm
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Q
    
# ─── AUTH ────────────────────────────────────────────────────────────────────

def home(request):
    doctors = Doctor.objects.filter(is_active=True)[:6]
    reviews = Review.objects.all().order_by('-id')[:6]
    tips = HealthTip.objects.all().order_by('-posted_at')[:6]
    return render(request, 'users/home.html', {
        'doctors': doctors,
        'reviews': reviews,
        'tips': tips,
    })

def register_patient(request):
    if request.method == 'POST':
        u_name   = request.POST.get('username', '').strip()
        u_email  = request.POST.get('email', '').strip()
        u_pass   = request.POST.get('password', '')
        u_fname  = request.POST.get('first_name', '').strip()
        u_lname  = request.POST.get('last_name', '').strip()
        u_phone  = request.POST.get('phone', '').strip()

        if not u_name or not u_pass:
            messages.error(request, "Username and Password are required.")
            return render(request, 'users/signup.html')

        if User.objects.filter(username=u_name).exists():
            messages.error(request, "Username already taken.")
            return render(request, 'users/signup.html')

        with transaction.atomic():
            user = User.objects.create_user(
                username=u_name, email=u_email, password=u_pass,
                first_name=u_fname, last_name=u_lname
            )
            PatientProfile.objects.create(user=user, phone=u_phone)
            login(request, user)
            messages.success(request, "Registration successful! Welcome.")
            return redirect('patient_dashboard')

    return render(request, 'users/register.html')


def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            if user.is_superuser:
                return redirect('admin_dashboard')
            if hasattr(user, 'doctor_profile'):
                return redirect('doctor_dashboard')
            return redirect('patient_dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'users/login.html', {'form': form})


def user_logout(request):
    logout(request)
    return redirect('login')


# ─── PATIENT PROFILE ─────────────────────────────────────────────────────────

@login_required
def patient_dashboard(request):
    my_appointments = Appointment.objects.filter(
        patient=request.user
    ).select_related('doctor__user', 'slot').order_by('-slot__date')
    return render(request, 'users/dashboard.html', {'appointments': my_appointments})


@login_required
def update_profile(request):
    profile, _ = PatientProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        request.user.first_name = request.POST.get('first_name', '')
        request.user.last_name  = request.POST.get('last_name', '')
        request.user.email      = request.POST.get('email', '')
        request.user.save()
        profile.phone         = request.POST.get('phone', '')
        profile.blood_group   = request.POST.get('blood_group', '')
        profile.address       = request.POST.get('address', '')
        profile.date_of_birth = request.POST.get('date_of_birth') or None
        profile.save()
        messages.success(request, "Profile updated successfully.")
        return redirect('patient_dashboard')
    return render(request, 'users/profile.html', {'profile': profile})


# ─── DOCTORS ─────────────────────────────────────────────────────────────────

@login_required
def list_doctors(request):
    speciality = request.GET.get('speciality', '').strip()
    name       = request.GET.get('name', '').strip()
    doctors = Doctor.objects.filter(is_active=True)
    if speciality:
        doctors = doctors.filter(speciality__icontains=speciality)
    if name:
        doctors = doctors.filter(user__last_name__icontains=name)
    specialities = Doctor.objects.filter(is_active=True).values_list('speciality', flat=True).distinct()
    return render(request, 'users/doctor_list.html', {
        'doctors': doctors,
        'specialities': specialities,
        'search_speciality': speciality,
        'search_name': name,
    })


@login_required
def doctor_profile(request, doctor_id):
    doctor  = get_object_or_404(Doctor, id=doctor_id)
    reviews = doctor.reviews.select_related('patient').order_by('-created_at')
    avg     = doctor.average_rating()
    already_reviewed = reviews.filter(patient=request.user).exists()
    return render(request, 'users/doctor_profile.html', {
        'doctor': doctor,
        'reviews': reviews,
        'avg_rating': avg,
        'already_reviewed': already_reviewed,
    })


@login_required
def view_slots(request, doctor_id):
    doctor = get_object_or_404(Doctor, id=doctor_id)
    available_slots = Availability.objects.filter(
        doctor=doctor, is_booked=False
    ).order_by('date', 'start_time')
    return render(request, 'users/slot_list.html', {'doctor': doctor, 'slots': available_slots})


# ─── BOOKING ─────────────────────────────────────────────────────────────────

@login_required
def book_appointment(request, slot_id):
    slot = get_object_or_404(Availability, id=slot_id)

    with transaction.atomic():
        current_slot = Availability.objects.select_for_update().get(id=slot_id)
        if current_slot.is_booked:
            messages.error(request, "This slot was just taken! Please choose another.")
            return redirect('list_doctors')

        existing_count = Appointment.objects.filter(
            doctor=slot.doctor, slot__date=slot.date
        ).count()
        new_q_number = existing_count + 1

        symptoms = request.POST.get('symptoms', '') if request.method == 'POST' else ''

        Appointment.objects.create(
            patient=request.user,
            doctor=slot.doctor,
            slot=current_slot,
            queue_number=new_q_number,
            symptoms=symptoms,
        )
        current_slot.is_booked = True
        current_slot.save()

    messages.success(request, f"Appointment booked! Your Queue Number is #{new_q_number}")
    return redirect('patient_dashboard')


@login_required
def appointment_history(request):
    appointments = Appointment.objects.filter(
        patient=request.user
    ).select_related('doctor__user', 'slot').order_by('-created_at')
    return render(request, 'users/appointment_history.html', {'appointments': appointments})



# ─── SYMPTOM CHECKER ─────────────────────────────────────────────────────────

@login_required
def symptom_checker(request):
    suggested_doctors = []
    symptoms_input = ''
    if request.method == 'POST':
        symptoms_input = request.POST.get('symptoms', '').strip()
        if symptoms_input:
            keywords = [s.strip().lower() for s in symptoms_input.split(',')]
            all_doctors = Doctor.objects.filter(is_active=True)
            for doc in all_doctors:
                doc_symptoms = [s.strip().lower() for s in doc.treated_symptoms.split(',')]
                if any(k in doc_symptoms for k in keywords):
                    suggested_doctors.append(doc)
    return render(request, 'users/symptom_checker.html', {
        'suggested_doctors': suggested_doctors,
        'symptoms_input': symptoms_input,
    })



# ─── REVIEW ──────────────────────────────────────────────────────────────────

@login_required
def leave_review(request, doctor_id):
    doctor = get_object_or_404(Doctor, id=doctor_id)
    if request.method == 'POST':
        rating  = int(request.POST.get('rating', 5))
        comment = request.POST.get('comment', '').strip()
        Review.objects.update_or_create(
            doctor=doctor, patient=request.user,
            defaults={'rating': rating, 'comment': comment}
        )
        messages.success(request, "Thank you for your review!")
        return redirect('doctor_profile', doctor_id=doctor_id)
    return redirect('doctor_profile', doctor_id=doctor_id)

def reviews(request):
    reviews = Review.objects.select_related('doctor', 'patient').order_by('-created_at')

    return render(request, 'users/reviews.html', {
        'reviews': reviews
    })

# ─── HEALTH TIPS ─────────────────────────────────────────────────────────────

def health_tips(request):
    tips = HealthTip.objects.order_by('-posted_at')
    return render(request, 'users/health_tips.html', {'tips': tips})


def custom_password_reset_view(request):
    if request.method == "POST":
        form = PasswordResetForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data.get('email')
            associated_users = User.objects.filter(Q(email=email))
            
            if associated_users.exists():
                form.save(
                    request=request,
                    use_https=request.is_secure(),
                    email_template_name='registration/password_reset_email.html',
                    subject_template_name='registration/password_reset_subject.txt'
                )
                return redirect('password_reset_done')
            else:
                messages.error(request, "No account found with this email address.")
    else:
        form = PasswordResetForm()
        # Add the placeholder and styles to the form field programmatically
        form.fields['email'].widget.attrs.update({
            'class': 'form-control-custom',
            'placeholder': 'example@domain.com',
            'type': 'email'
        })
        
    return render(request, 'users/password_reset_form.html', {'form': form})

def custom_password_reset_done_view(request):
    return render(request, 'users/password_reset_done.html')