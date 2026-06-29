from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Patient(models.Model):
    GENDER_CHOICES = [
        ('M', 'Мужской'),
        ('F', 'Женский'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True, related_name='patient')
    first_name = models.CharField('Имя', max_length=100)
    last_name = models.CharField('Фамилия', max_length=100)
    patronymic = models.CharField('Отчество', max_length=100, blank=True, null=True)
    birth_date = models.DateField('Дата рождения', null=True, blank=True)
    gender = models.CharField('Пол', max_length=1, choices=GENDER_CHOICES, blank=True, null=True)
    phone = models.CharField('Телефон', max_length=20, blank=True)
    email = models.EmailField('Email', blank=True)
    address = models.TextField('Адрес', blank=True)
    passport_data = models.CharField('Паспортные данные', max_length=100, blank=True)
    snils = models.CharField('СНИЛС', max_length=14, blank=True)
    polis = models.CharField('Полис ОМС', max_length=16, blank=True)
    created_at = models.DateTimeField('Дата регистрации', auto_now_add=True)

    class Meta:
        verbose_name = 'Пациент'
        verbose_name_plural = 'Пациенты'
        ordering = ['last_name', 'first_name']
        permissions = [
            ("can_view_own_appointments", "Может просматривать свои записи"),
            ("can_view_own_medical_records", "Может просматривать свои медкарты"),
            ("can_view_own_prescriptions", "Может просматривать свои рецепты"),
            ("can_edit_own_profile", "Может редактировать свой профиль"),
        ]

    def __str__(self):
        return f"{self.last_name} {self.first_name} {self.patronymic or ''}".strip()

    def get_full_name(self):
        return f"{self.last_name} {self.first_name} {self.patronymic or ''}".strip()


class Doctor(models.Model):
    SPECIALIZATION_CHOICES = [
        ('therapist', 'Терапевт'),
        ('cardiologist', 'Кардиолог'),
        ('neurologist', 'Невролог'),
        ('surgeon', 'Хирург'),
        ('pediatrician', 'Педиатр'),
        ('ophthalmologist', 'Офтальмолог'),
        ('dentist', 'Стоматолог'),
        ('gynecologist', 'Гинеколог'),
        ('orthopedist', 'Ортопед'),
        ('endocrinologist', 'Эндокринолог'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True, related_name='doctor')
    first_name = models.CharField('Имя', max_length=100)
    last_name = models.CharField('Фамилия', max_length=100)
    patronymic = models.CharField('Отчество', max_length=100, blank=True, null=True)
    specialization = models.CharField('Специализация', max_length=50, choices=SPECIALIZATION_CHOICES)
    experience_years = models.IntegerField('Стаж (лет)', default=0)
    phone = models.CharField('Телефон', max_length=20, blank=True)
    email = models.EmailField('Email', blank=True)
    office_number = models.CharField('Номер кабинета', max_length=10, blank=True)
    schedule = models.TextField('График работы', blank=True)
    is_active = models.BooleanField('Активен', default=True)
    created_at = models.DateTimeField('Дата регистрации', auto_now_add=True)

    class Meta:
        verbose_name = 'Врач'
        verbose_name_plural = 'Врачи'
        ordering = ['last_name', 'first_name']
        permissions = [
            ("can_view_all_patients", "Может просматривать всех пациентов"),
            ("can_view_patient_details", "Может просматривать детали пациентов"),
            ("can_create_appointment", "Может создавать записи"),
            ("can_edit_own_appointments", "Может редактировать свои записи"),
            ("can_create_medical_record", "Может создавать медзаписи"),
            ("can_create_prescription", "Может создавать рецепты"),
            ("can_view_own_statistics", "Может просматривать свою статистику"),
            ("can_view_today_schedule", "Может просматривать расписание на сегодня"),
        ]

    def __str__(self):
        return f"{self.last_name} {self.first_name} ({self.get_specialization_display()})"

    def get_full_name(self):
        return f"{self.last_name} {self.first_name} {self.patronymic or ''}".strip()

    def get_specialization_display(self):
        return dict(self.SPECIALIZATION_CHOICES).get(self.specialization, self.specialization)


class Appointment(models.Model):
    STATUS_CHOICES = [
        ('scheduled', 'Запланирован'),
        ('completed', 'Завершен'),
        ('cancelled', 'Отменен'),
        ('missed', 'Неявка'),
    ]

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, verbose_name='Пациент', related_name='appointments')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, verbose_name='Врач', related_name='appointments')
    appointment_date = models.DateTimeField('Дата и время приема')
    reason = models.TextField('Причина обращения')
    diagnosis = models.TextField('Диагноз', blank=True, null=True)
    treatment = models.TextField('Назначенное лечение', blank=True, null=True)
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='scheduled')
    notes = models.TextField('Заметки врача', blank=True, null=True)
    created_at = models.DateTimeField('Создано', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлено', auto_now=True)

    class Meta:
        verbose_name = 'Запись на прием'
        verbose_name_plural = 'Записи на прием'
        ordering = ['-appointment_date']

    def __str__(self):
        return f"{self.patient} - {self.doctor} - {self.appointment_date}"


class MedicalRecord(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, verbose_name='Пациент',
                                related_name='medical_records')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, verbose_name='Врач', related_name='medical_records')
    record_date = models.DateTimeField('Дата записи', default=timezone.now)
    complaints = models.TextField('Жалобы')
    anamnesis = models.TextField('Анамнез', blank=True)
    examination = models.TextField('Данные осмотра', blank=True)
    diagnosis = models.TextField('Диагноз')
    treatment = models.TextField('Лечение')
    recommendations = models.TextField('Рекомендации', blank=True)
    next_appointment = models.DateTimeField('Следующий прием', blank=True, null=True)

    class Meta:
        verbose_name = 'Медицинская запись'
        verbose_name_plural = 'Медицинские записи'
        ordering = ['-record_date']

    def __str__(self):
        return f"Запись от {self.record_date} - {self.patient}"


class Prescription(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, verbose_name='Пациент', related_name='prescriptions')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, verbose_name='Врач', related_name='prescriptions')
    medication = models.CharField('Название лекарства', max_length=200)
    dosage = models.CharField('Дозировка', max_length=100)
    duration = models.CharField('Длительность приема', max_length=100)
    issue_date = models.DateTimeField('Дата выдачи', default=timezone.now)
    expiry_date = models.DateTimeField('Срок действия', blank=True, null=True)
    notes = models.TextField('Примечания', blank=True)

    class Meta:
        verbose_name = 'Рецепт'
        verbose_name_plural = 'Рецепты'
        ordering = ['-issue_date']

    def __str__(self):
        return f"Рецепт для {self.patient} - {self.medication}"