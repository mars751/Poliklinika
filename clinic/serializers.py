from rest_framework import serializers
from django.utils import timezone
from .models import Patient, Doctor, Appointment, Diagnosis, Prescription


class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = [
            'id',
            'pin',
            'full_name',
            'birth_date',
            'gender',
            'phone',
            'email',
            'address',
            'document_number',
            'created_at',
        ]

    def validate_pin(self, value):
        if not value.isdigit() or len(value) != 14:
            raise serializers.ValidationError('Pin должен состоять из 14 цифр.')
        return value

    def validate_full_name(self, value):
        if len(value) < 3 or len(value) > 200:
            raise serializers.ValidationError('FullName должен быть от 3 до 200 символов.')
        return value

    def validate_birth_date(self, value):
        if value >= timezone.now().date():
            raise serializers.ValidationError('BirthDate должен быть меньше текущей даты.')
        return value


class DoctorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Doctor
        fields = [
            'id',
            'user',
            'full_name',
            'specialization',
            'phone',
            'email',
            'room_number',
        ]


class AppointmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = [
            'id',
            'patient',
            'doctor',
            'start_time',
            'end_time',
            'reason',
            'status',
            'created_at',
        ]
        read_only_fields = ['status', 'created_at']

    def validate(self, attrs):
        doctor = attrs.get('doctor')
        start_time = attrs.get('start_time')
        end_time = attrs.get('end_time')

        if start_time >= end_time:
            raise serializers.ValidationError('start_time должен быть меньше end_time.')

        exists = Appointment.objects.filter(
            doctor=doctor,
            status=Appointment.STATUS_SCHEDULED,
            start_time__lt=end_time,
            end_time__gt=start_time
        ).exists()

        if exists:
            raise serializers.ValidationError(
                'У этого врача уже есть прием в это время.'
            )

        return attrs


class AppointmentStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=[
        Appointment.STATUS_SCHEDULED,
        Appointment.STATUS_COMPLETED,
        Appointment.STATUS_CANCELED,
    ])


class DiagnosisSerializer(serializers.ModelSerializer):
    class Meta:
        model = Diagnosis
        fields = [
            'id',
            'appointment',
            'description',
            'created_by',
            'created_at',
        ]
        read_only_fields = ['appointment', 'created_by', 'created_at']


class PrescriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Prescription
        fields = [
            'id',
            'appointment',
            'medication',
            'dosage',
            'instructions',
            'created_by',
            'created_at',
        ]
        read_only_fields = ['appointment', 'created_by', 'created_at']