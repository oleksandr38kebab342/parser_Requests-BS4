"""Завантажити параметри Django, щоб автономні модулі могли використовувати ORM."""
import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.append(str(BASE_DIR))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "parser_app.settings")

import django

django.setup()
