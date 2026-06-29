from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from django.core.exceptions import PermissionDenied
from functools import wraps
from datetime import datetime, timedelta

from .models import Patient, Doctor, Appointment, MedicalRecord, Prescription
from .forms import (
    PatientForm, DoctorForm, AppointmentForm,
    MedicalRecordForm, PrescriptionForm, UserRegistrationForm
)


# ==================== ФУНКЦИИ ПРОВЕРКИ РОЛЕЙ ====================

def is_doctor(user):
    """Проверка, является ли пользователь врачом"""
    return user.is_authenticated and hasattr(user, 'doctor') and user.doctor is not None


def is_patient(user):
    """Проверка, является ли пользователь пациентом"""
    return user.is_authenticated and hasattr(user, 'patient') and user.patient is not None


def is_admin(user):
    """Проверка, является ли пользователь администратором"""
    return user.is_authenticated and (user.is_staff or user.is_superuser)


def admin_only(view_func):
    """Декоратор - доступ только для администраторов"""

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not is_admin(request.user):
            messages.error(request, 'Доступ запрещен! Требуются права администратора.')
            return redirect('home')
        return view_func(request, *args, **kwargs)

    return wrapper


def doctor_only(view_func):
    """Декоратор - доступ только для врачей"""

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not is_doctor(request.user):
            messages.error(request, 'Доступ запрещен! Только для врачей.')
            return redirect('home')
        return view_func(request, *args, **kwargs)

    return wrapper


def patient_only(view_func):
    """Декоратор - доступ только для пациентов"""

    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not is_patient(request.user):
            messages.error(request, 'Доступ запрещен! Только для пациентов.')
            return redirect('home')
        return view_func(request, *args, **kwargs)

    return wrapper


# ==================== АУТЕНТИФИКАЦИЯ ====================

def home(request):
    """Главная страница"""
    return render(request, 'Med/home.html')


def register(request):
    """Регистрация нового пользователя"""
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            role = form.cleaned_data.get('role', 'patient')

            if role == 'patient':
                Patient.objects.create(
                    user=user,
                    first_name=form.cleaned_data['first_name'],
                    last_name=form.cleaned_data['last_name'],
                    birth_date=None,
                    gender='M',
                    phone='',
                    email=form.cleaned_data['email']
                )
                messages.success(request, f'Добро пожаловать, {user.username}! Вы зарегистрированы как пациент.')

            elif role == 'doctor':
                Doctor.objects.create(
                    user=user,
                    first_name=form.cleaned_data['first_name'],
                    last_name=form.cleaned_data['last_name'],
                    specialization=form.cleaned_data.get('specialization', 'therapist'),
                    experience_years=form.cleaned_data.get('experience_years', 0),
                    phone='',
                    email=form.cleaned_data['email'],
                    office_number=form.cleaned_data.get('office_number', ''),
                    is_active=True
                )
                messages.success(request, f'Добро пожаловать, {user.username}! Вы зарегистрированы как врач.')

            login(request, user)
            return redirect('home')
    else:
        form = UserRegistrationForm()

    return render(request, 'Med/register.html', {'form': form})


def login_view(request):
    """Вход в систему"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Добро пожаловать, {username}!')

            # Перенаправление в зависимости от роли
            if is_admin(user):
                return redirect('admin:index')
            elif is_doctor(user):
                return redirect('doctor_appointments')
            elif is_patient(user):
                return redirect('patient_dashboard')
            else:
                return redirect('home')
        else:
            messages.error(request, 'Неверное имя пользователя или пароль.')
    return render(request, 'Med/login.html')


def logout_view(request):
    """Выход из системы"""
    logout(request)
    messages.success(request, 'Вы успешно вышли из системы.')
    return redirect('home')


# ==================== ПРОСМОТР (ДЛЯ ВСЕХ АВТОРИЗОВАННЫХ) ====================

@login_required
def patient_list(request):
    """Список пациентов (только просмотр) - доступно всем авторизованным"""
    patients = Patient.objects.all()

    search_query = request.GET.get('search', '')
    if search_query:
        patients = patients.filter(
            Q(last_name__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(phone__icontains=search_query)
        )

    return render(request, 'Med/patient_list.html', {'patients': patients})


@login_required
def patient_detail(request, pk):
    """Просмотр информации о пациенте"""
    patient = get_object_or_404(Patient, pk=pk)

    # Пациент может видеть только свою карту
    if is_patient(request.user) and request.user.patient.id != patient.id:
        messages.error(request, 'Вы можете просматривать только свою карту')
        return redirect('patient_dashboard')

    appointments = Appointment.objects.filter(patient=patient).order_by('-appointment_date')
    medical_records = MedicalRecord.objects.filter(patient=patient).order_by('-record_date')

    return render(request, 'Med/patient_detail.html', {
        'patient': patient,
        'appointments': appointments,
        'medical_records': medical_records,
    })


@login_required
def doctor_list(request):
    """Список врачей (только просмотр)"""
    doctors = Doctor.objects.all()

    search_query = request.GET.get('search', '')
    if search_query:
        doctors = doctors.filter(
            Q(last_name__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(specialization__icontains=search_query)
        )

    return render(request, 'Med/doctor_list.html', {'doctors': doctors})


@login_required
def doctor_detail(request, pk):
    """Просмотр информации о враче"""
    doctor = get_object_or_404(Doctor, pk=pk)
    return render(request, 'Med/doctor_detail.html', {'doctor': doctor})


# ==================== ТОЛЬКО ДЛЯ АДМИНИСТРАТОРОВ (CRUD) ====================

# ==================== ДОБАВЛЕНИЕ И РЕДАКТИРОВАНИЕ ПАЦИЕНТОВ (ДЛЯ АДМИНОВ И ВРАЧЕЙ) ====================

@login_required
@user_passes_test(lambda u: is_admin(u) or is_doctor(u))
def patient_create(request):
    """Создание пациента - для администраторов и врачей"""
    if request.method == 'POST':
        form = PatientForm(request.POST)
        if form.is_valid():
            patient = form.save()
            messages.success(request, f'Пациент {patient.get_full_name()} успешно добавлен!')
            return redirect('patient_list')
    else:
        form = PatientForm()
    return render(request, 'Med/patient_form.html', {'form': form, 'title': 'Добавить пациента'})

@login_required
@user_passes_test(lambda u: is_admin(u) or is_doctor(u))
def patient_edit(request, pk):
    """Редактирование пациента - для администраторов и врачей"""
    patient = get_object_or_404(Patient, pk=pk)
    if request.method == 'POST':
        form = PatientForm(request.POST, instance=patient)
        if form.is_valid():
            form.save()
            messages.success(request, 'Данные пациента обновлены!')
            return redirect('patient_detail', pk=pk)
    else:
        form = PatientForm(instance=patient)
    return render(request, 'Med/patient_form.html', {'form': form, 'title': 'Редактировать пациента'})

# ==================== ТОЛЬКО ДЛЯ АДМИНИСТРАТОРОВ (CRUD) ====================
# Удаление пациента остается только для администраторов
@login_required
@admin_only
def patient_delete(request, pk):
    """Удаление пациента - ТОЛЬКО ДЛЯ АДМИНОВ"""
    patient = get_object_or_404(Patient, pk=pk)
    if request.method == 'POST':
        patient_name = patient.get_full_name()
        patient.delete()
        messages.success(request, f'Пациент {patient_name} полностью удален из системы!')
        return redirect('patient_list')
    return render(request, 'Med/patient_confirm_delete.html', {'patient': patient})

@login_required
@admin_only
def patient_delete(request, pk):
    """Удаление пациента - ТОЛЬКО ДЛЯ АДМИНОВ (полное удаление)"""
    patient = get_object_or_404(Patient, pk=pk)
    if request.method == 'POST':
        patient_name = patient.get_full_name()
        patient.delete()
        messages.success(request, f'Пациент {patient_name} полностью удален из системы!')
        return redirect('patient_list')
    return render(request, 'Med/patient_confirm_delete.html', {'patient': patient})


@login_required
@admin_only
def doctor_create(request):
    """Создание врача - ТОЛЬКО ДЛЯ АДМИНОВ"""
    if request.method == 'POST':
        form = DoctorForm(request.POST)
        if form.is_valid():
            doctor = form.save()
            messages.success(request, f'Врач {doctor.last_name} {doctor.first_name} успешно добавлен!')
            return redirect('doctor_list')
    else:
        form = DoctorForm()
    return render(request, 'Med/doctor_form.html', {'form': form, 'title': 'Добавить врача'})


@login_required
@admin_only
def doctor_edit(request, pk):
    """Редактирование врача - ТОЛЬКО ДЛЯ АДМИНОВ"""
    doctor = get_object_or_404(Doctor, pk=pk)
    if request.method == 'POST':
        form = DoctorForm(request.POST, instance=doctor)
        if form.is_valid():
            form.save()
            messages.success(request, 'Данные врача обновлены!')
            return redirect('doctor_detail', pk=pk)
    else:
        form = DoctorForm(instance=doctor)
    return render(request, 'Med/doctor_form.html', {'form': form, 'title': 'Редактировать врача'})


@login_required
@admin_only
def doctor_delete(request, pk):
    """Удаление врача - ТОЛЬКО ДЛЯ АДМИНОВ (полное удаление)"""
    doctor = get_object_or_404(Doctor, pk=pk)

    if request.method == 'POST':
        doctor_name = doctor.get_full_name()
        doctor.delete()
        messages.success(request, f'Врач {doctor_name} полностью удален из системы!')
        return redirect('doctor_list')
    return render(request, 'Med/doctor_confirm_delete.html', {'doctor': doctor})


# ==================== ДЛЯ ВРАЧЕЙ ====================

@login_required
@doctor_only
def doctor_appointments(request):
    """Врач видит ТОЛЬКО свои записи"""
    appointments = Appointment.objects.filter(doctor=request.user.doctor).order_by('-appointment_date')

    status_filter = request.GET.get('status', '')
    if status_filter:
        appointments = appointments.filter(status=status_filter)

    return render(request, 'Med/doctor_appointments.html', {'appointments': appointments})


@login_required
@doctor_only
def doctor_create_appointment(request):
    """Врач может создавать записи ТОЛЬКО к себе"""
    if request.method == 'POST':
        form = AppointmentForm(request.POST)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.doctor = request.user.doctor

            # Проверка на занятость времени
            if Appointment.objects.filter(doctor=appointment.doctor,
                                          appointment_date=appointment.appointment_date).exists():
                messages.error(request, 'Это время уже занято!')
            else:
                appointment.save()
                messages.success(request, 'Запись создана!')
                return redirect('doctor_appointments')
    else:
        form = AppointmentForm(initial={'doctor': request.user.doctor})
        form.fields['doctor'].queryset = Doctor.objects.filter(id=request.user.doctor.id)
        form.fields['doctor'].widget.attrs['disabled'] = True

    return render(request, 'Med/appointment_form.html', {'form': form, 'title': 'Создать запись'})


@login_required
@doctor_only
def doctor_edit_appointment(request, pk):
    """Врач может редактировать ТОЛЬКО свои записи"""
    appointment = get_object_or_404(Appointment, pk=pk, doctor=request.user.doctor)

    if request.method == 'POST':
        form = AppointmentForm(request.POST, instance=appointment)
        if form.is_valid():
            form.save()
            messages.success(request, 'Запись обновлена!')
            return redirect('doctor_appointments')
    else:
        form = AppointmentForm(instance=appointment)

    return render(request, 'Med/appointment_form.html', {'form': form, 'title': 'Редактировать запись'})


@login_required
@doctor_only
def doctor_today_schedule(request):
    """Расписание врача на сегодня"""
    today = timezone.now().date()
    appointments = Appointment.objects.filter(
        doctor=request.user.doctor,
        appointment_date__date=today
    ).order_by('appointment_date')

    return render(request, 'Med/doctor_today.html', {
        'appointments': appointments,
        'today': today
    })


@login_required
@doctor_only
def doctor_statistics(request):
    """Статистика врача"""
    doctor = request.user.doctor

    total = Appointment.objects.filter(doctor=doctor).count()
    completed = Appointment.objects.filter(doctor=doctor, status='completed').count()
    scheduled = Appointment.objects.filter(doctor=doctor, status='scheduled').count()
    cancelled = Appointment.objects.filter(doctor=doctor, status='cancelled').count()

    context = {
        'doctor': doctor,
        'total': total,
        'completed': completed,
        'scheduled': scheduled,
        'cancelled': cancelled,
        'completion_rate': round((completed / total * 100), 1) if total > 0 else 0,
    }

    return render(request, 'Med/doctor_statistics.html', context)


# ==================== ДЛЯ ПАЦИЕНТОВ ====================

@login_required
@patient_only
def patient_dashboard(request):
    """Личный кабинет пациента"""
    patient = request.user.patient

    appointments = Appointment.objects.filter(patient=patient).order_by('-appointment_date')[:10]
    medical_records = MedicalRecord.objects.filter(patient=patient).order_by('-record_date')[:5]
    prescriptions = Prescription.objects.filter(patient=patient).order_by('-issue_date')[:5]

    return render(request, 'Med/patient_dashboard.html', {
        'patient': patient,
        'appointments': appointments,
        'medical_records': medical_records,
        'prescriptions': prescriptions,
    })


@login_required
@patient_only
def patient_appointments(request):
    """Пациент видит ТОЛЬКО свои записи"""
    appointments = Appointment.objects.filter(patient=request.user.patient).order_by('-appointment_date')
    return render(request, 'Med/patient_appointments.html', {'appointments': appointments})


@login_required
@patient_only
def patient_medical_records(request):
    """Пациент видит ТОЛЬКО свои медкарты"""
    records = MedicalRecord.objects.filter(patient=request.user.patient).order_by('-record_date')
    return render(request, 'Med/patient_medical_records.html', {'records': records})


@login_required
@patient_only
def patient_prescriptions(request):
    """Пациент видит ТОЛЬКО свои рецепты"""
    prescriptions = Prescription.objects.filter(patient=request.user.patient).order_by('-issue_date')
    return render(request, 'Med/patient_prescriptions.html', {'prescriptions': prescriptions})


@login_required
@patient_only
def patient_edit_profile(request):
    """Пациент может редактировать ТОЛЬКО свой профиль"""
    patient = request.user.patient
    if request.method == 'POST':
        form = PatientForm(request.POST, instance=patient)
        if form.is_valid():
            form.save()
            messages.success(request, 'Профиль обновлен!')
            return redirect('patient_dashboard')
    else:
        form = PatientForm(instance=patient)

    return render(request, 'Med/patient_edit_profile.html', {'form': form, 'patient': patient})


# ==================== ЗАПИСИ (ОБЩИЕ) ====================

@login_required
def appointment_list(request):
    """Список записей (разный для разных ролей)"""
    if is_admin(request.user):
        appointments = Appointment.objects.all()
    elif is_doctor(request.user):
        appointments = Appointment.objects.filter(doctor=request.user.doctor)
    elif is_patient(request.user):
        appointments = Appointment.objects.filter(patient=request.user.patient)
    else:
        appointments = Appointment.objects.none()

    status_filter = request.GET.get('status', '')
    if status_filter:
        appointments = appointments.filter(status=status_filter)

    return render(request, 'Med/appointment_list.html', {'appointments': appointments})


@login_required
def appointment_detail(request, pk):
    """Просмотр деталей записи"""
    appointment = get_object_or_404(Appointment, pk=pk)

    if is_patient(request.user) and appointment.patient != request.user.patient:
        messages.error(request, 'Вы можете просматривать только свои записи')
        return redirect('patient_dashboard')
    if is_doctor(request.user) and appointment.doctor != request.user.doctor:
        messages.error(request, 'Вы можете просматривать только свои записи')
        return redirect('doctor_appointments')

    return render(request, 'Med/appointment_detail.html', {'appointment': appointment})


@login_required
@user_passes_test(lambda u: is_doctor(u) or is_admin(u))
def appointment_create(request):
    """Создание записи - только для врачей и админов"""
    if request.method == 'POST':
        form = AppointmentForm(request.POST)
        if form.is_valid():
            appointment = form.save()
            messages.success(request, f'Запись создана на {appointment.appointment_date}')
            return redirect('appointment_list')
    else:
        form = AppointmentForm()
    return render(request, 'Med/appointment_form.html', {'form': form, 'title': 'Создать запись'})


@login_required
@user_passes_test(lambda u: is_doctor(u) or is_admin(u))
def appointment_edit(request, pk):
    """Редактирование записи - только для врачей и админов"""
    appointment = get_object_or_404(Appointment, pk=pk)

    if is_doctor(request.user) and appointment.doctor != request.user.doctor:
        messages.error(request, 'Вы можете редактировать только свои записи')
        return redirect('appointment_list')

    if request.method == 'POST':
        form = AppointmentForm(request.POST, instance=appointment)
        if form.is_valid():
            form.save()
            messages.success(request, 'Запись обновлена!')
            return redirect('appointment_list')
    else:
        form = AppointmentForm(instance=appointment)
    return render(request, 'Med/appointment_form.html', {'form': form, 'title': 'Редактировать запись'})


@login_required
@admin_only
def appointment_delete(request, pk):
    """Удаление записи - только для админов"""
    appointment = get_object_or_404(Appointment, pk=pk)
    if request.method == 'POST':
        appointment.delete()
        messages.success(request, 'Запись удалена!')
        return redirect('appointment_list')
    return render(request, 'Med/appointment_confirm_delete.html', {'appointment': appointment})


# ==================== МЕДИЦИНСКИЕ ЗАПИСИ ====================

@login_required
def medical_record_list(request, patient_id):
    """Список медзаписей пациента"""
    patient = get_object_or_404(Patient, pk=patient_id)

    if is_patient(request.user) and request.user.patient.id != patient.id:
        messages.error(request, 'Вы можете просматривать только свои медицинские записи')
        return redirect('patient_dashboard')

    records = MedicalRecord.objects.filter(patient=patient).order_by('-record_date')
    return render(request, 'Med/medical_record_list.html', {'patient': patient, 'records': records})


@login_required
@user_passes_test(lambda u: is_doctor(u) or is_admin(u))
def medical_record_create(request, patient_id):
    """Создание медзаписи - только для врачей и админов"""
    patient = get_object_or_404(Patient, pk=patient_id)

    if request.method == 'POST':
        form = MedicalRecordForm(request.POST)
        if form.is_valid():
            record = form.save(commit=False)
            record.patient = patient
            if is_doctor(request.user):
                record.doctor = request.user.doctor
            record.save()
            messages.success(request, 'Медицинская запись добавлена!')
            return redirect('medical_record_list', patient_id=patient.id)
    else:
        form = MedicalRecordForm()

    return render(request, 'Med/medical_record_form.html', {
        'form': form,
        'patient': patient,
        'title': 'Добавить медицинскую запись'
    })