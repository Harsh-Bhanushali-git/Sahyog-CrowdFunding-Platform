#!/usr/bin/env bash
set -o errexit

pip install --upgrade pip "setuptools<81"
pip install Django==5.2 gunicorn==23.0.0 psycopg2-binary==2.9.10 "razorpay==1.4.2" whitenoise==6.12.0 dj-database-url==2.3.0

python manage.py collectstatic --no-input
python manage.py migrate
