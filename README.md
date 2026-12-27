# ASTRAE

[Open astraee](https://astraee.vercel.app/) · Sign-in requires a private account. This installation keeps public registration closed.

Django application for comparing offers, saving items, booking events and managing coupons and rewards. The Atlas migration uses the Django MongoDB backend, ObjectId routes and Django authentication. Customer and staff views are separate.

## Local setup

From App, use Python 3.12 and a virtual environment. Run `pip install -r requirements.txt`. Export the variables in .env.example in your shell. Set a random DJANGO_SECRET_KEY and a MongoDB URI ending in /rushi_astrae. Use a dedicated database user for this database only. Existing SQL data is neither imported nor modified.

For a fresh installation run `python manage.py migrate --run-syncdb` once. Check indexes after model changes. This initial schema bootstrap does not upgrade existing data. Run `python manage.py runserver` and open /api/health. For real installations create a private administrator via `python manage.py createsuperuser`.

## Isolated QA

Only on an empty, dedicated QA database set SAMPLE_ONLY=1 and run `python seed_sample.py /private/path/roles.json`. This writes random customer and staff logins once. Keep registration closed and the credentials outside Git. Verify sign-in, staff restrictions and create/read/update/delete operations. Do not mix QA records with customer records.

## Deployment

Use the App directory, set the server variables on the host and run `python manage.py collectstatic --noinput`. Serve ASTRAE.wsgi:application. Recheck health, both dashboards and persistence. Provider-backed pricing and coupon verification are pending. Never claim a partner booking based solely on a local record.
