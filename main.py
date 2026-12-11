import os
import sys
import webbrowser
from threading import Timer

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

from django.core.management import execute_from_command_line


def open_browser():
    webbrowser.open("http://127.0.0.1:8000/")


if __name__ == "__main__":
    Timer(2, open_browser).start()
    sys.argv = ["manage.py", "runserver"]
    execute_from_command_line(sys.argv)