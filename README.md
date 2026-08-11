Habot Booking Backend

Django REST API for managing Parents, Learning Support Assistants (LSAs), bookings, payments, authentication, and booking availability.

Technology Stack

Python

Django 6.1

Django REST Framework

Simple JWT

SQLite / PostgreSQL support

Pytest + pytest-django

Requests

GitHub Actions

Features

Parent registration and management

LSA search by availability and skill

Booking creation and listing

Double-booking prevention

Mock payment service

Payment webhook

Payment success/failure handling

JWT authentication

Query optimization using select_related

Automated tests

GitHub Actions CI

API Endpoints

Authentication

POST /api/v1/auth/register/
POST /api/v1/auth/token/
POST /api/v1/auth/token/refresh/
GET  /api/v1/auth/me/

Parent

POST /api/v1/parents/

LSA Search

GET /api/v1/lsas/search/
GET /api/v1/lsas/search/?skill=reading

Bookings

POST /api/v1/bookings/
GET  /api/v1/bookings/
GET  /api/v1/bookings/<id>/

Payments

POST /api/v1/payments/
POST /api/v1/payments/mock/
POST /api/v1/payments/webhook/

Database Relationships

Parent ───< Booking >─── LSAProfile
                │
                └── Payment

A booking connects a Parent and LSA. A Payment belongs to a Booking.

Query Optimization

Booking queries use Django's select_related() to load the related Parent and LSA efficiently.

This helps prevent N+1 database queries when displaying booking lists.

Payment Flow

Booking
   ↓
Payment Service
   ↓
Mock Payment API
   ↓
Payment
   ↓
Webhook
   ↓
Booking CONFIRMED / FAILED

Payment and booking updates in the webhook are handled inside a database transaction.

Testing

Install dependencies:

pip install -r requirements.txt

Run tests:

pytest

Current test suite:

7 passed

Tests cover booking validation, overlapping bookings, LSA search, payment success/failure, and duplicate payments.

GitHub Actions

GitHub Actions automatically installs dependencies and runs pytest whenever changes are pushed to GitHub.

Workflow:

Push → GitHub Actions → Install dependencies → Run tests → PASS/FAIL

Setup

git clone https://github.com/mrritiksharma0299/habot-booking-backend.git
cd habot-booking-backend

python -m venv venv
venv\Scripts\activate

pip install -r requirements.txt
python manage.py migrate
python manage.py runserver

Author

Ritik Sharma

Email: mrritiksharma0299@gmail.com

GitHub: https://github.com/mrritiksharma0299

Repository: https://github.com/mrritiksharma0299/habot-booking-backend
