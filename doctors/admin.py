from django.contrib import admin
from .models import Doctor, Availability, Appointment
admin.site.register(Doctor)
admin.site.register(Availability)
admin.site.register(Appointment)
