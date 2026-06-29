from django.contrib import admin
from .models import Patient, Doctor, Appointment, MedicalRecord, Prescription

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('user', 'last_name', 'first_name', 'specialization', 'experience_years', 'office_number')
    list_filter = ('specialization', 'is_active')
    search_fields = ('last_name', 'first_name', 'specialization', 'phone')
    fieldsets = (
        ('Связь с пользователем', {
            'fields': ('user',)  # ← Добавьте это поле
        }),
        ('Основная информация', {
            'fields': ('first_name', 'last_name', 'patronymic', 'specialization', 'experience_years')
        }),
        ('Контактные данные', {
            'fields': ('phone', 'email', 'office_number')
        }),
        ('Рабочая информация', {
            'fields': ('schedule', 'is_active')
        }),
    )

# Остальные регистрации
admin.site.register(Patient)
admin.site.register(Appointment)
admin.site.register(MedicalRecord)
admin.site.register(Prescription)