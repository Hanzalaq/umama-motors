# Umama Motors — Car Dealership Platform

A full-stack car dealership website for **Umama Motors**, Pune. It combines a public,
database-driven showroom website with a private admin dashboard for managing vehicles,
leads, enquiries, showroom media and business settings.

Built with Flask and the same application-factory / blueprint architecture as the
Estora reference project, but fully custom-branded and content-independent.

## Features

**Public website**
- Home page with hero, featured & latest vehicles, about, showroom video + map,
  testimonials, FAQ and a contact/enquiry form.
- `/inventory` — real database filtering: brand, model, body type, fuel,
  transmission, availability, price, year, KM, owners, seats and features.
- `/vehicle/<id>` — photo gallery, full specifications, features list and an
  enquiry form that automatically creates a lead.
- Fully responsive, premium dark/gold identity (`#0d1117` / `#d4af37`).

**Admin dashboard**
- Login/logout with hand-rolled session authentication and CSRF protection.
- Vehicle CRUD with image upload and image URLs.
- Primary-image management.
- Lead management with an 8-step pipeline:
  New, Contacted, Follow-up, Qualified, Visit Scheduled,
  Negotiation, Converted, Lost.
- Enquiry management linked to leads and vehicles.
- Media manager for showroom gallery uploads and showroom video.
- Showroom video support for uploaded files and YouTube/Vimeo embeds.
- Business and showroom settings stored as key/value pairs.

**Admin login**

The local admin login is available at:

`http://127.0.0.1:5000/admin/login`

Admin credentials are configured through environment variables and are intentionally
not stored in this repository.

## Tech Stack

- Python 3.14
- Flask 3.1
- Flask-SQLAlchemy
- SQLite for local development
- PostgreSQL/MySQL supported through `DATABASE_URL` for production
- Jinja2 server-rendered templates
- Werkzeug password hashing
- CSRF protection
- Gunicorn for production serving

## Project Layout

```text
app/
  __init__.py        # app factory: config, db, blueprints, guards, template helpers
  config.py          # configuration, environment variables, database and upload limits

  models/
    # SQLAlchemy models:
    # Vehicle, VehicleImage, Lead, Enquiry,
    # Setting, AdminUser, Media and shared constants

  services/
    # auth, security, image uploads,
    # settings and database seeding

  routes/
    # main public routes
    # admin authentication
    # admin dashboard
    # admin vehicles
    # admin leads
    # admin enquiries
    # admin media
    # admin settings

  templates/
    # public, admin and error templates

  static/
    # CSS, JavaScript, logo, videos and uploads

run.py               # application entry point
requirements.txt     # Python dependencies
Procfile             # production WSGI command
.env.example         # environment variable template
```

## Getting Started

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure environment variables

Copy the example environment file:

```bash
copy .env.example .env
```

Then configure the required values in `.env`.

Example:

```env
SECRET_KEY=your-secret-key
ADMIN_EMAIL=your-admin-email
ADMIN_PASSWORD=your-secure-password
DATABASE_URL=sqlite:///umama_motors.db
```

**Never commit `.env` to Git.**

The `.env.example` file is safe to commit because it contains placeholders rather
than real credentials.

### 3. Create the database tables

```bash
flask init-db
```

### 4. Seed the database

```bash
flask seed
```

The seed command creates the required database structure and initial/demo data.

### 5. Run the development server

```bash
python run.py
```

Or:

```bash
flask --app run run
```

Open the public website:

`http://127.0.0.1:5000/`

Open the admin login:

`http://127.0.0.1:5000/admin/login`

## Admin Access

Admin credentials are intentionally **not documented in this repository**.

They are configured through the local `.env` file:

```env
ADMIN_EMAIL=your-admin-email
ADMIN_PASSWORD=your-secure-password
```

For production, the same variables should be configured privately through the
deployment platform's environment-variable system.

Do not put administrator credentials in:

- GitHub
- README files
- source code
- screenshots
- public documentation
- frontend JavaScript
- HTML templates

## CLI Commands

| Command | Purpose |
| --- | --- |
| `flask init-db` | Create all database tables |
| `flask seed` | Create tables and seed demo data |
| `flask reset-db` | Drop all tables, recreate and reseed |

> `flask reset-db` is destructive. Do not use it on a production database.

## Business Settings

Business information is managed through the admin dashboard rather than being
hardcoded throughout the public website.

The settings system supports:

- Business name
- Tagline
- Logo
- About text
- Phone
- WhatsApp
- Email
- Address
- Business hours
- Social media links

This allows the same application architecture to be customized for different
automotive businesses without rebuilding the public website from scratch.

## Security

- Passwords are hashed using Werkzeug.
- CSRF protection is applied to state-changing requests.
- Admin routes are protected with authentication.
- Upload size is limited.
- Uploaded file extensions are validated.
- Uploaded files are renamed to generated filenames.
- File paths are not trusted directly from clients.
- Secrets and administrator credentials are supplied through environment variables.
- `.env` must not be committed to version control.

## Local Development

The local development server is not automatically started when the computer
restarts.

Start it with:

```bash
python run.py
```

Then access:

```text
Public website:
http://127.0.0.1:5000/

Admin login:
http://127.0.0.1:5000/admin/login
```

## Deployment

The application exposes the Flask WSGI application as:

```text
run:app
```

For production, use a WSGI server such as Gunicorn.

Example:

```bash
gunicorn "run:app" -b 0.0.0.0:8000
```

Production environment variables should be configured privately through the
deployment platform:

```text
SECRET_KEY
ADMIN_EMAIL
ADMIN_PASSWORD
DATABASE_URL
```

Do not commit production credentials to GitHub.

For production deployments, use a persistent database such as PostgreSQL or
MySQL rather than relying on the local SQLite database.

Uploaded media should also use persistent storage appropriate for the deployment
platform.

## Development vs Production

### Local development

```text
.env
    ↓
Local Flask application
    ↓
SQLite
    ↓
http://127.0.0.1:5000/
```

### Production

```text
Private environment variables
    ↓
Production Flask application
    ↓
Persistent production database
    ↓
Production media storage
    ↓
Public domain
```

The source code can remain public while credentials and production infrastructure
remain private.