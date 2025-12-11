#!/usr/bin/env python
import os
import sys
import django


def initialize_database():
    """Ініціалізація бази даних з таблицями при старті"""
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "parser_app.settings")
    django.setup()
    
    from django.core.management import call_command
    
    # Виконуємо міграції
    print("📊 Застосування міграцій...")
    call_command('migrate', '--run-syncdb', verbosity=1)
    print("✅ База даних ініціалізована")


def main():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "parser_app.settings")
    
    # Ініціалізуємо БД при першому запуску
    if len(sys.argv) == 1 or sys.argv[1] != 'migrate':
        try:
            initialize_database()
        except Exception as e:
            print(f"⚠️ Помилка ініціалізації БД: {e}")
    
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and available on your PYTHONPATH environment variable? Did you forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
