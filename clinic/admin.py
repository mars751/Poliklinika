from django.contrib import admin
from .models import UserProfile, Patient, Doctor, Appointment, Diagnosis, Prescription


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'role']
    search_fields = ['user__username', 'role']


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ['id', 'pin', 'full_name', 'birth_date', 'gender', 'phone', 'created_at']
    search_fields = ['pin', 'full_name', 'phone']
    list_filter = ['gender', 'created_at', 'is_deleted']


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ['id', 'full_name', 'specialization', 'phone', 'room_number']
    search_fields = ['full_name', 'specialization']


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['id', 'patient', 'doctor', 'start_time', 'end_time', 'status']
    list_filter = ['status', 'start_time']
    search_fields = ['patient__full_name', 'doctor__full_name']


@admin.register(Diagnosis)
class DiagnosisAdmin(admin.ModelAdmin):
    list_display = ['id', 'appointment', 'created_by', 'created_at']


@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    list_display = ['id', 'appointment', 'medication', 'created_by', 'created_at']