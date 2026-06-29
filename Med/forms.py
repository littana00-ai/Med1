from django import forms
from Med.models import Patient, Doctor, Appointment, MedicalRecord, Prescription
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm


class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = '__all__'
        exclude = ['user', 'created_at']
        widgets = {
            'birth_date': forms.DateInput(attrs={'type': 'date'}),
            'address': forms.Textarea(attrs={'rows': 3}),
        }


class DoctorForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = ['first_name', 'last_name', 'patronymic', 'specialization',
                  'experience_years', 'phone', 'email', 'office_number', 'schedule']
        widgets = {
            'schedule': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'specialization': forms.Select(attrs={'class': 'form-select'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'patronymic': forms.TextInput(attrs={'class': 'form-control'}),
            'experience_years': forms.NumberInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'office_number': forms.TextInput(attrs={'class': 'form-control'}),
        }


class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['patient', 'doctor', 'appointment_date', 'reason', 'diagnosis', 'treatment', 'status', 'notes']
        widgets = {
            'appointment_date': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'reason': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'diagnosis': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
            'treatment': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
            'patient': forms.Select(attrs={'class': 'form-select'}),
            'doctor': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }


class MedicalRecordForm(forms.ModelForm):
    class Meta:
        model = MedicalRecord
        fields = '__all__'
        exclude = ['record_date']
        widgets = {
            'record_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'complaints': forms.Textarea(attrs={'rows': 3}),
            'anamnesis': forms.Textarea(attrs={'rows': 3}),
            'examination': forms.Textarea(attrs={'rows': 3}),
            'diagnosis': forms.Textarea(attrs={'rows': 2}),
            'treatment': forms.Textarea(attrs={'rows': 2}),
            'recommendations': forms.Textarea(attrs={'rows': 2}),
            'next_appointment': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }


class PrescriptionForm(forms.ModelForm):
    class Meta:
        model = Prescription
        fields = '__all__'
        exclude = ['issue_date']
        widgets = {
            'issue_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'expiry_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }


class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=100, required=True, label='Имя')
    last_name = forms.CharField(max_length=100, required=True, label='Фамилия')

    # Добавляем выбор роли
    ROLE_CHOICES = [
        ('patient', 'Пациент'),
        ('doctor', 'Врач'),
    ]
    role = forms.ChoiceField(choices=ROLE_CHOICES, label='Кто вы?', widget=forms.RadioSelect)

    # Дополнительные поля для врача
    specialization = forms.CharField(max_length=100, required=False, label='Специализация')
    experience_years = forms.IntegerField(required=False, label='Стаж (лет)')
    office_number = forms.CharField(max_length=10, required=False, label='Номер кабинета')

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'role',
                  'specialization', 'experience_years', 'office_number',
                  'password1', 'password2']


from django import forms
from .models import Appointment
from django.core.exceptions import ValidationError


class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['patient', 'doctor', 'appointment_date', 'reason', 'diagnosis', 'treatment', 'status', 'notes']
        widgets = {
            'appointment_date': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'reason': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'diagnosis': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
            'treatment': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
            'patient': forms.Select(attrs={'class': 'form-select'}),
            'doctor': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        doctor = cleaned_data.get('doctor')
        appointment_date = cleaned_data.get('appointment_date')

        if doctor and appointment_date:
            # Проверяем, есть ли уже запись на это время к этому врачу
            existing_appointment = Appointment.objects.filter(
                doctor=doctor,
                appointment_date=appointment_date
            ).exclude(pk=self.instance.pk if self.instance.pk else None)

            if existing_appointment.exists():
                raise ValidationError('На это время уже есть запись к выбранному врачу. Выберите другое время.')

        return cleaned_data