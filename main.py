import os
from sahyog.wsgi import application

app = application

if __name__ == "__main__":
    # For local development
    from django.core.management import execute_from_command_line
    execute_from_command_line(["", "runserver", "0.0.0.0:5000"])
