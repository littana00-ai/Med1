import os
import django
from datetime import datetime, timedelta
import random

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Med.settings')
django.setup()

from django.contrib.auth.models import User
from Med.models import Patient, Doctor, Appointment, MedicalRecord, Prescription


def create_test_data():
    print("=" * 60)
    print("Начинаем заполнение базы данных тестовыми данными...")
    print("=" * 60)

    # ==================== ОЧИСТКА СТАРЫХ ДАННЫХ ====================
    print("\n0. Очистка старых данных...")

    Prescription.objects.all().delete()
    MedicalRecord.objects.all().delete()
    Appointment.objects.all().delete()
    Patient.objects.all().delete()
    Doctor.objects.all().delete()

    # Удаляем пользователей, кроме суперпользователей
    User.objects.filter(is_superuser=False).delete()

    print("  Старые данные удалены")

    # ==================== СОЗДАНИЕ ВРАЧЕЙ ====================
    print("\n1. Создание врачей...")

    doctors_data = [
        {
            'username': 'ivanov_doctor',
            'password': 'doctor123',
            'first_name': 'Александр',
            'last_name': 'Иванов',
            'patronymic': 'Петрович',
            'specialization': 'therapist',
            'experience_years': 15,
            'phone': '+7-999-111-2233',
            'email': 'ivanov@med.ru',
            'office_number': '101',
            'schedule': 'Пн-Пт 9:00-18:00, Сб 10:00-15:00'
        },
        {
            'username': 'petrova_doctor',
            'password': 'doctor123',
            'first_name': 'Елена',
            'last_name': 'Петрова',
            'patronymic': 'Сергеевна',
            'specialization': 'cardiologist',
            'experience_years': 12,
            'phone': '+7-999-222-3344',
            'email': 'petrova@med.ru',
            'office_number': '202',
            'schedule': 'Пн,Ср,Пт 10:00-16:00'
        },
        {
            'username': 'sidorov_doctor',
            'password': 'doctor123',
            'first_name': 'Михаил',
            'last_name': 'Сидоров',
            'patronymic': 'Алексеевич',
            'specialization': 'neurologist',
            'experience_years': 8,
            'phone': '+7-999-333-4455',
            'email': 'sidorov@med.ru',
            'office_number': '303',
            'schedule': 'Вт-Чт 11:00-17:00, Сб 9:00-13:00'
        },
        {
            'username': 'kuznetsova_doctor',
            'password': 'doctor123',
            'first_name': 'Ольга',
            'last_name': 'Кузнецова',
            'patronymic': 'Владимировна',
            'specialization': 'pediatrician',
            'experience_years': 20,
            'phone': '+7-999-444-5566',
            'email': 'kuznetsova@med.ru',
            'office_number': '104',
            'schedule': 'Пн-Пт 8:00-14:00'
        },
        {
            'username': 'morozov_doctor',
            'password': 'doctor123',
            'first_name': 'Дмитрий',
            'last_name': 'Морозов',
            'patronymic': 'Игоревич',
            'specialization': 'surgeon',
            'experience_years': 10,
            'phone': '+7-999-555-6677',
            'email': 'morozov@med.ru',
            'office_number': '205',
            'schedule': 'Пн,Ср,Пт 14:00-20:00'
        }
    ]

    doctors = []
    for doc_data in doctors_data:
        # Создаем пользователя
        user = User.objects.create_user(
            username=doc_data['username'],
            password=doc_data['password'],
            email=doc_data['email'],
            first_name=doc_data['first_name'],
            last_name=doc_data['last_name'],
            is_staff=False,  # Врачи НЕ имеют доступа к админке
            is_superuser=False
        )

        # Создаем врача
        doctor = Doctor.objects.create(
            user=user,
            first_name=doc_data['first_name'],
            last_name=doc_data['last_name'],
            patronymic=doc_data['patronymic'],
            specialization=doc_data['specialization'],
            experience_years=doc_data['experience_years'],
            phone=doc_data['phone'],
            email=doc_data['email'],
            office_number=doc_data['office_number'],
            schedule=doc_data['schedule'],
            is_active=True
        )
        print(f"  Создан врач: {doctor.last_name} {doctor.first_name} ({doctor.get_specialization_display()})")
        print(f"    Логин: {doc_data['username']}, Пароль: {doc_data['password']}")
        doctors.append(doctor)

    # ==================== СОЗДАНИЕ ПАЦИЕНТОВ ====================
    print("\n2. Создание пациентов...")

    patients_data = [
        # Пациенты для врача Иванова (терапевт)
        {'username': 'smirnov_patient', 'first_name': 'Иван', 'last_name': 'Смирнов', 'patronymic': 'Алексеевич',
         'birth_date': '1990-05-15', 'gender': 'M', 'phone': '+7-912-111-11-11', 'email': 'smirnov@mail.ru',
         'address': 'ул. Ленина, д. 10, кв. 5'},
        {'username': 'volkova_patient', 'first_name': 'Мария', 'last_name': 'Волкова', 'patronymic': 'Дмитриевна',
         'birth_date': '1985-08-22', 'gender': 'F', 'phone': '+7-912-222-22-22', 'email': 'volkova@mail.ru',
         'address': 'ул. Советская, д. 5, кв. 12'},
        # Пациенты для врача Петровой (кардиолог)
        {'username': 'morozov_patient', 'first_name': 'Петр', 'last_name': 'Морозов', 'patronymic': 'Иванович',
         'birth_date': '1978-03-10', 'gender': 'M', 'phone': '+7-912-333-33-33', 'email': 'morozov@mail.ru',
         'address': 'пр. Мира, д. 15, кв. 8'},
        {'username': 'novikova_patient', 'first_name': 'Анна', 'last_name': 'Новикова', 'patronymic': 'Павловна',
         'birth_date': '1995-11-30', 'gender': 'F', 'phone': '+7-912-444-44-44', 'email': 'novikova@mail.ru',
         'address': 'ул. Гагарина, д. 20, кв. 3'},
        # Пациенты для врача Сидорова (невролог)
        {'username': 'fedotov_patient', 'first_name': 'Сергей', 'last_name': 'Федотов', 'patronymic': 'Николаевич',
         'birth_date': '1982-07-19', 'gender': 'M', 'phone': '+7-912-555-55-55', 'email': 'fedotov@mail.ru',
         'address': 'ул. Кирова, д. 7, кв. 45'},
        {'username': 'grigorieva_patient', 'first_name': 'Екатерина', 'last_name': 'Григорьева',
         'patronymic': 'Андреевна',
         'birth_date': '1992-12-05', 'gender': 'F', 'phone': '+7-912-666-66-66', 'email': 'grigorieva@mail.ru',
         'address': 'ул. Пушкина, д. 3, кв. 67'},
        # Пациенты для врача Кузнецовой (педиатр)
        {'username': 'kozlov_child', 'first_name': 'Артем', 'last_name': 'Козлов', 'patronymic': 'Денисович',
         'birth_date': '2015-04-20', 'gender': 'M', 'phone': '+7-912-777-77-77', 'email': 'kozlov_family@mail.ru',
         'address': 'ул. Чапаева, д. 12, кв. 9'},
        {'username': 'sokolova_child', 'first_name': 'Виктория', 'last_name': 'Соколова', 'patronymic': 'Алексеевна',
         'birth_date': '2018-09-15', 'gender': 'F', 'phone': '+7-912-888-88-88', 'email': 'sokolova_family@mail.ru',
         'address': 'ул. Лермонтова, д. 8, кв. 15'},
        # Пациенты для врача Морозова (хирург)
        {'username': 'belov_patient', 'first_name': 'Владимир', 'last_name': 'Белов', 'patronymic': 'Сергеевич',
         'birth_date': '1975-06-25', 'gender': 'M', 'phone': '+7-912-999-99-99', 'email': 'belov@mail.ru',
         'address': 'ул. Октябрьская, д. 25, кв. 34'},
        {'username': 'romanova_patient', 'first_name': 'Татьяна', 'last_name': 'Романова', 'patronymic': 'Викторовна',
         'birth_date': '1988-02-14', 'gender': 'F', 'phone': '+7-912-000-00-00', 'email': 'romanova@mail.ru',
         'address': 'ул. Садовая, д. 4, кв. 56'},
    ]

    patients = []
    for pat_data in patients_data:
        # Создаем пользователя
        user = User.objects.create_user(
            username=pat_data['username'],
            password='patient123',
            email=pat_data['email'],
            first_name=pat_data['first_name'],
            last_name=pat_data['last_name'],
            is_staff=False,
            is_superuser=False
        )

        # Создаем пациента
        patient = Patient.objects.create(
            user=user,
            first_name=pat_data['first_name'],
            last_name=pat_data['last_name'],
            patronymic=pat_data['patronymic'],
            birth_date=pat_data['birth_date'],
            gender=pat_data['gender'],
            phone=pat_data['phone'],
            email=pat_data['email'],
            address=pat_data['address']
        )
        print(f"  Создан пациент: {patient.last_name} {patient.first_name}")
        print(f"    Логин: {pat_data['username']}, Пароль: patient123")
        patients.append(patient)

    # ==================== ПРИВЯЗКА ПАЦИЕНТОВ К ВРАЧАМ ====================
    # Распределяем пациентов по врачам (по 2 на каждого)
    patient_doctor_mapping = [
        (patients[0], doctors[0]),  # Смирнов -> Иванов
        (patients[1], doctors[0]),  # Волкова -> Иванов
        (patients[2], doctors[1]),  # Морозов -> Петрова
        (patients[3], doctors[1]),  # Новикова -> Петрова
        (patients[4], doctors[2]),  # Федотов -> Сидоров
        (patients[5], doctors[2]),  # Григорьева -> Сидоров
        (patients[6], doctors[3]),  # Козлов -> Кузнецова
        (patients[7], doctors[3]),  # Соколова -> Кузнецова
        (patients[8], doctors[4]),  # Белов -> Морозов
        (patients[9], doctors[4]),  # Романова -> Морозов
    ]

    # ==================== СОЗДАНИЕ ЗАПИСЕЙ НА ПРИЕМ ====================
    print("\n3. Создание записей на прием...")

    current_date = datetime.now()
    appointment_reasons = [
        'Плановый осмотр',
        'Головные боли',
        'Повышенное давление',
        'Боли в спине',
        'Кашель и температура',
        'Плохое самочувствие',
        'Консультация',
        'Профилактический осмотр'
    ]

    appointments = []
    for patient, doctor in patient_doctor_mapping:
        # Создаем 3 записи для каждого пациента
        for j in range(3):
            appointment_date = current_date - timedelta(days=random.randint(1, 60))
            appointment_date = appointment_date.replace(hour=random.randint(9, 17), minute=0)

            statuses = ['completed', 'completed', 'scheduled']
            status = statuses[j] if j < len(statuses) else 'scheduled'

            appointment = Appointment.objects.create(
                patient=patient,
                doctor=doctor,
                appointment_date=appointment_date,
                reason=random.choice(appointment_reasons),
                status=status,
                diagnosis='Диагноз установлен' if status == 'completed' else '',
                treatment='Назначено лечение' if status == 'completed' else ''
            )
            appointments.append(appointment)

    print(f"  Создано {len(appointments)} записей на прием")

    # ==================== СОЗДАНИЕ МЕДИЦИНСКИХ ЗАПИСЕЙ ====================
    print("\n4. Создание медицинских записей...")

    medical_data = [
        {'complaints': 'Головная боль, головокружение', 'diagnosis': 'Мигрень',
         'treatment': 'Сон, покой, обезболивающие'},
        {'complaints': 'Боль в груди, одышка', 'diagnosis': 'Стенокардия', 'treatment': 'Нитроглицерин, покой'},
        {'complaints': 'Повышенное давление, усталость', 'diagnosis': 'Гипертония',
         'treatment': 'Снижение соли, лекарства'},
        {'complaints': 'Боль в пояснице', 'diagnosis': 'Остеохондроз', 'treatment': 'ЛФК, массаж, мази'},
        {'complaints': 'Кашель, температура 38', 'diagnosis': 'ОРВИ', 'treatment': 'Обильное питье, постельный режим'},
    ]

    medical_records = []
    for patient, doctor in patient_doctor_mapping:
        for k in range(2):
            record_data = random.choice(medical_data)
            record_date = current_date - timedelta(days=random.randint(1, 90))

            record = MedicalRecord.objects.create(
                patient=patient,
                doctor=doctor,
                record_date=record_date,
                complaints=record_data['complaints'],
                anamnesis='Хронических заболеваний не выявлено',
                examination='Общее состояние удовлетворительное',
                diagnosis=record_data['diagnosis'],
                treatment=record_data['treatment'],
                recommendations='При необходимости повторный прием'
            )
            medical_records.append(record)

    print(f"  Создано {len(medical_records)} медицинских записей")

    # ==================== СОЗДАНИЕ РЕЦЕПТОВ ====================
    print("\n5. Создание рецептов...")

    medications = [
        {'medication': 'Парацетамол', 'dosage': '500 мг 3 раза в день', 'duration': '5 дней'},
        {'medication': 'Амоксициллин', 'dosage': '500 мг 2 раза в день', 'duration': '7 дней'},
        {'medication': 'Лизиноприл', 'dosage': '10 мг 1 раз в день', 'duration': '30 дней'},
        {'medication': 'Ибупрофен', 'dosage': '400 мг при боли', 'duration': 'По необходимости'},
    ]

    prescriptions = []
    for patient, doctor in patient_doctor_mapping:
        for k in range(2):
            med_data = random.choice(medications)
            issue_date = current_date - timedelta(days=random.randint(1, 30))
            expiry_date = issue_date + timedelta(days=random.randint(30, 180))

            prescription = Prescription.objects.create(
                patient=patient,
                doctor=doctor,
                medication=med_data['medication'],
                dosage=med_data['dosage'],
                duration=med_data['duration'],
                issue_date=issue_date,
                expiry_date=expiry_date,
                notes='Принимать согласно инструкции'
            )
            prescriptions.append(prescription)

    print(f"  Создано {len(prescriptions)} рецептов")

    # ==================== ВЫВОД ИТОГОВОЙ СТАТИСТИКИ ====================
    print("\n" + "=" * 60)
    print("ИТОГОВАЯ СТАТИСТИКА ЗАГРУЗКИ ДАННЫХ:")
    print("=" * 60)
    print(f"  Создано врачей: {Doctor.objects.count()}")
    print(f"  Создано пациентов: {Patient.objects.count()}")
    print(f"  Создано записей: {Appointment.objects.count()}")
    print(f"  Создано медицинских записей: {MedicalRecord.objects.count()}")
    print(f"  Создано рецептов: {Prescription.objects.count()}")

    print("\n" + "=" * 60)
    print("ДАННЫЕ ДЛЯ ВХОДА:")
    print("=" * 60)

    print("\n--- ВРАЧИ (пароль: doctor123) ---")
    for doctor in doctors:
        print(f"  Логин: {doctor.user.username} | Пароль: doctor123 | {doctor.get_full_name()}")

    print("\n--- ПАЦИЕНТЫ (пароль: patient123) ---")
    for patient in patients:
        print(f"  Логин: {patient.user.username} | Пароль: patient123 | {patient.get_full_name()}")

    print("\n--- АДМИНИСТРАТОРЫ ---")
    print(f"  Логин: Dima | Пароль: User228228")
    print(f"  Логин: Argent | Пароль: User228228")

    print("\n" + "=" * 60)
    print("Заполнение базы данных завершено успешно!")
    print("=" * 60)


if __name__ == '__main__':
    create_test_data()