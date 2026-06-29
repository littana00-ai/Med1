from django.contrib import admin
from django.urls import path
from . import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register, name='register'),

    # Панели для разных ролей
    path('patient/dashboard/', views.patient_dashboard, name='patient_dashboard'),
    path('patient/appointments/', views.patient_appointments, name='patient_appointments'),
    path('patient/medical-records/', views.patient_medical_records, name='patient_medical_records'),
    path('patient/prescriptions/', views.patient_prescriptions, name='patient_prescriptions'),
    path('patient/edit-profile/', views.patient_edit_profile, name='patient_edit_profile'),

    path('doctor/appointments/', views.doctor_appointments, name='doctor_appointments'),
    path('doctor/appointments/create/', views.doctor_create_appointment, name='doctor_create_appointment'),
    path('doctor/appointments/<int:pk>/edit/', views.doctor_edit_appointment, name='doctor_edit_appointment'),
    path('doctor/today/', views.doctor_today_schedule, name='doctor_today'),
    path('doctor/statistics/', views.doctor_statistics, name='doctor_statistics'),

    # Пациенты (общий просмотр)
    path('patients/', views.patient_list, name='patient_list'),
    path('patients/<int:pk>/', views.patient_detail, name='patient_detail'),

    # Пациенты (только для админов)
    path('patients/create/', views.patient_create, name='patient_create'),
    path('patients/<int:pk>/edit/', views.patient_edit, name='patient_edit'),
    path('patients/<int:pk>/delete/', views.patient_delete, name='patient_delete'),

    # Врачи (общий просмотр)
    path('doctors/', views.doctor_list, name='doctor_list'),
    path('doctors/<int:pk>/', views.doctor_detail, name='doctor_detail'),

    # Врачи (только для админов)
    path('doctors/create/', views.doctor_create, name='doctor_create'),
    path('doctors/<int:pk>/edit/', views.doctor_edit, name='doctor_edit'),
    path('doctors/<int:pk>/delete/', views.doctor_delete, name='doctor_delete'),

    # Записи
    path('appointments/', views.appointment_list, name='appointment_list'),
    path('appointments/<int:pk>/', views.appointment_detail, name='appointment_detail'),
    path('appointments/create/', views.appointment_create, name='appointment_create'),
    path('appointments/<int:pk>/edit/', views.appointment_edit, name='appointment_edit'),
    path('appointments/<int:pk>/delete/', views.appointment_delete, name='appointment_delete'),

    # Медицинские записи
    path('patient/<int:patient_id>/medical-records/', views.medical_record_list, name='medical_record_list'),
    path('patient/<int:patient_id>/medical-record/create/', views.medical_record_create, name='medical_record_create'),
]