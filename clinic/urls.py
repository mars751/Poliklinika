from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    PatientViewSet,
    DoctorViewSet,
    AppointmentViewSet,
    AddDiagnosisView,
    AddPrescriptionView,
)

router = DefaultRouter()
router.register(r'patients', PatientViewSet, basename='patients')
router.register(r'doctors', DoctorViewSet, basename='doctors')
router.register(r'appointments', AppointmentViewSet, basename='appointments')

urlpatterns = [
    path('', include(router.urls)),

    path(
        'appointments/<int:appointment_id>/diagnosis/',
        AddDiagnosisView.as_view(),
        name='add-diagnosis'
    ),

    path(
        'appointments/<int:appointment_id>/prescription/',
        AddPrescriptionView.as_view(),
        name='add-prescription'
    ),
]