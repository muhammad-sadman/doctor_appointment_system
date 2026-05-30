from django.db import models
from django.contrib.auth.models import User

class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='doctor_profile')
    speciality = models.CharField(max_length=100)
    bio = models.TextField()
    fee = models.DecimalField(max_digits=10, decimal_places=2)
    treated_symptoms = models.TextField(help_text="Separate symptoms by commas", blank=True)
    
    # This is the field we are focusing on
    profile_pic = models.ImageField(upload_to='doctors/', blank=True, null=True)
    
    experience_years = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Dr. {self.user.get_full_name() or self.user.username} ({self.speciality})"

    def average_rating(self):
        reviews = self.reviews.all()
        if reviews.exists():
            return round(sum(r.rating for r in reviews) / reviews.count(), 1)
        return None

class Availability(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='slots')
    date = models.DateField()
    start_time = models.TimeField()
    is_booked = models.BooleanField(default=False)

    class Meta:
        unique_together = ('doctor', 'date', 'start_time')
        verbose_name_plural = "Availabilities"
        ordering = ['date', 'start_time']

    def __str__(self):
        status = "Booked" if self.is_booked else "Available"
        return f"{self.doctor} - {self.date} at {self.start_time} ({status})"

class Appointment(models.Model):
    STATUS = (
        ('Pending', 'Pending'),
        ('Accepted', 'Accepted'),
        ('Rejected', 'Rejected'),
        ('Completed', 'Completed'),
    )
    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='appointments')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='doctor_appointments')
    slot = models.OneToOneField(Availability, on_delete=models.CASCADE, related_name='appointment_detail')
    queue_number = models.PositiveIntegerField()
    status = models.CharField(max_length=20, choices=STATUS, default='Pending')
    symptoms = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_completed = models.BooleanField(default=False)

    def __str__(self):
        return f"Q{self.queue_number} - {self.patient.username} with {self.doctor} on {self.slot.date}"
    
   