from django.urls import path
from Med import views  # или from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('patient/<int:patient_id>/medical_records/', views.medical_record_list, name='medical_record_list'),
    path('patient/<int:patient_id>/medical_record/create/', views.medical_record_create, name='medical_record_create'),
    path('doctor/statistics/', views.doctor_statistics, name='doctor_statistics'),
]
