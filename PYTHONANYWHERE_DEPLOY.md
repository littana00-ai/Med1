# Деплой на PythonAnywhere

Везде ниже замени `YOUR_USERNAME` на свой логин PythonAnywhere.

## 1. Загрузить проект

Рекомендуемый путь на PythonAnywhere:

```bash
/home/YOUR_USERNAME/Med
```

Загрузи туда файлы проекта. Не загружай `.venv`, `.idea`, `__pycache__` и `staticfiles`.

Если нужны текущие локальные данные, загрузи `db.sqlite3` вручную. Если нужен чистый сайт, не загружай `db.sqlite3`: база создастся после миграций.

## 2. Создать виртуальное окружение

Используй Python 3.13, если он доступен в аккаунте PythonAnywhere. Если его нет, используй Python 3.12 или новее.

```bash
mkvirtualenv --python=/usr/bin/python3.13 med-env
pip install -r /home/YOUR_USERNAME/Med/requirements.txt
```

Если Python 3.13 недоступен:

```bash
mkvirtualenv --python=/usr/bin/python3.12 med-env
pip install -r /home/YOUR_USERNAME/Med/requirements.txt
```

## 3. Подготовить Django

```bash
cd /home/YOUR_USERNAME/Med
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py createsuperuser
```

## 4. Настроить вкладку Web

На PythonAnywhere открой вкладку Web и укажи:

- Source code: `/home/YOUR_USERNAME/Med`
- Working directory: `/home/YOUR_USERNAME/Med`
- Virtualenv: `/home/YOUR_USERNAME/.virtualenvs/med-env`
- Static files URL: `/static/`
- Static files directory: `/home/YOUR_USERNAME/Med/staticfiles`

## 5. Настроить WSGI

Во вкладке Web открой WSGI-файл и замени его содержимое на содержимое файла `pythonanywhere_wsgi.py`.

После этого в WSGI-файле замени все `YOUR_USERNAME` на свой реальный логин PythonAnywhere.

Обязательно поставь длинный секретный ключ:

```python
os.environ.setdefault('DJANGO_SECRET_KEY', 'put-a-long-random-secret-here')
```

Если твой домен `dima1333.pythonanywhere.com`, оставь такие значения:

```python
os.environ.setdefault('DJANGO_ALLOWED_HOSTS', 'dima1333.pythonanywhere.com')
os.environ.setdefault('DJANGO_CSRF_TRUSTED_ORIGINS', 'https://dima1333.pythonanywhere.com')
```

Эти production-настройки должны быть включены:

```python
os.environ.setdefault('DJANGO_SECURE_SSL_REDIRECT', 'True')
os.environ.setdefault('DJANGO_SESSION_COOKIE_SECURE', 'True')
os.environ.setdefault('DJANGO_CSRF_COOKIE_SECURE', 'True')
```

Для первого запуска оставь HSTS равным `0`. Включай его только после проверки, что сайт стабильно открывается по HTTPS:

```python
os.environ.setdefault('DJANGO_SECURE_HSTS_SECONDS', '31536000')
```

## 6. Перезагрузить сайт

Нажми Reload во вкладке Web.

Если не загружается CSS, проверь static mapping:

```text
/static/ -> /home/YOUR_USERNAME/Med/staticfiles
```

После исправления static mapping снова выполни:

```bash
python manage.py collectstatic --noinput
```

И затем снова нажми Reload.
