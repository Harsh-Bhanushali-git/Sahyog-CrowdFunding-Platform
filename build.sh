#!/usr/bin/env bash
set -o errexit

pip install --upgrade pip "setuptools<81"
pip install Django==5.2 gunicorn==23.0.0 psycopg2-binary==2.9.10 "razorpay==1.4.2" whitenoise==6.12.0 dj-database-url==2.3.0

# Show which database host is being used (password is hidden)
echo "DATABASE_URL host check:"
echo "$DATABASE_URL" | sed 's/:\/\/[^:]*:[^@]*@/:\/\/***:***@/'

# Fail clearly if still pointing to Replit internal database
if echo "$DATABASE_URL" | grep -q "helium"; then
  echo "ERROR: DATABASE_URL is still pointing to the Replit internal database."
  echo "Please set DATABASE_URL in Render's Environment Variables to your Neon.tech URL."
  exit 1
fi

python manage.py collectstatic --no-input
python manage.py migrate
