from rest_framework import viewsets, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated

from .models import Patient, Doctor, Appointment, Diagnosis, Prescription
from .serializers import (
    PatientSerializer,
    DoctorSerializer,
    AppointmentSerializer,
    AppointmentStatusSerializer,
    DiagnosisSerializer,
    PrescriptionSerializer,
)
from .permissions import (
    IsAdminRole,
    IsAdminOrRegistrar,
    IsAdminDoctorOrRegistrar,
    IsDoctorRole,
    get_user_role,
)


class PatientViewSet(viewsets.ModelViewSet):
    serializer_class = PatientSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Patient.objects.filter(is_deleted=False).order_by('-created_at')

        query = self.request.query_params.get('query')
        pin = self.request.query_params.get('pin')

        if query:
            queryset = queryset.filter(full_name__icontains=query)

        if pin:
            queryset = queryset.filter(pin=pin)

        return queryset

    def get_permissions(self):
        if self.action == 'destroy':
            return [IsAuthenticated(), IsAdminRole()]

        if self.action in ['create', 'update', 'partial_update']:
            return [IsAuthenticated(), IsAdminOrRegistrar()]

        return [IsAuthenticated()]

    def destroy(self, request, *args, **kwargs):
        patient = self.get_object()
        patient.is_deleted = True
        patient.save()
        return Response({'detail': 'Пациент удален.'}, status=status.HTTP_204_NO_CONTENT)


class DoctorViewSet(viewsets.ModelViewSet):
    queryset = Doctor.objects.all().order_by('full_name')
    serializer_class = DoctorSerializer

    def get_permissions(self):
        role = get_user_role(self.request.user)

        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAuthenticated(), IsAdminRole()]

        return [IsAuthenticated()]


class AppointmentViewSet(viewsets.ModelViewSet):
    serializer_class = AppointmentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        role = get_user_role(user)

        queryset = Appointment.objects.all().order_by('-start_time')

        if role == 'doctor':
            try:
                doctor = user.doctor_profile
                queryset = queryset.filter(doctor=doctor)
            except Doctor.DoesNotExist:
                queryset = queryset.none()

        return queryset

    def get_permissions(self):
        if self.action in ['create']:
            return [IsAuthenticated(), IsAdminOrRegistrar()]

        if self.action in ['update_status']:
            return [IsAuthenticated(), IsAdminDoctorOrRegistrar()]

        return [IsAuthenticated()]

    @action(detail=True, methods=['put'], url_path='status')
    def update_status(self, request, pk=None):
        appointment = self.get_object()
        serializer = AppointmentStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        appointment.status = serializer.validated_data['status']
        appointment.save()

        return Response(AppointmentSerializer(appointment).data)


class AddDiagnosisView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, appointment_id):
        appointment = Appointment.objects.get(id=appointment_id)

        role = get_user_role(request.user)

        if role not in ['admin', 'doctor']:
            return Response(
                {'detail': 'Только Admin или Doctor может добавить диагноз.'},
                status=status.HTTP_403_FORBIDDEN
            )

        if appointment.status != Appointment.STATUS_COMPLETED:
            return Response(
                {'detail': 'Диагноз можно добавить только к завершенному приему.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if hasattr(appointment, 'diagnosis'):
            return Response(
                {'detail': 'Диагноз уже добавлен.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = DiagnosisSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(
            appointment=appointment,
            created_by=request.user
        )

        return Response(serializer.data, status=status.HTTP_201_CREATED)


class AddPrescriptionView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, appointment_id):
        appointment = Appointment.objects.get(id=appointment_id)

        role = get_user_role(request.user)

        if role not in ['admin', 'doctor']:
            return Response(
                {'detail': 'Только Admin или Doctor может выписать рецепт.'},
                status=status.HTTP_403_FORBIDDEN
            )

        if not hasattr(appointment, 'diagnosis'):
            return Response(
                {'detail': 'Рецепт можно добавить только после постановки диагноза.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if hasattr(appointment, 'prescription'):
            return Response(
                {'detail': 'Рецепт уже добавлен.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = PrescriptionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(
            appointment=appointment,
            created_by=request.user
        )

        return Response(serializer.data, status=status.HTTP_201_CREATED)