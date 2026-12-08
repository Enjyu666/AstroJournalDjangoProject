# 🔭 AstroJournal

AstroJournal is a Django web application for astronomy enthusiasts who want to organise their observations, keep track of their equipment, and explore the night sky.

Users can browse a catalogue of celestial objects, record and rate their observations, upload images, manage their astronomy equipment, and plan future observing sessions.

**Live application:** [http://13.53.201.222](http://13.53.201.222)

## ✨ Features

### Accounts and profiles

- User registration, login and logout.
- Custom user model with unique email addresses.
- Personal profiles with profile pictures, location and biography.
- Users can choose whether their profiles are public or private.
- Private profiles are accessible only to their owners.
- New users are assigned the catalogue viewer role.

### Celestial object catalogue

- Browse celestial objects, including planets, stars, constellations, satellites, clusters, nebulae, comets and galaxies.
- View individual object details.
- Search and filter objects by type.
- Add objects to and remove them from a personal favourites list.
- Create, edit and delete catalogue entries according to user permissions.

### Astronomy equipment

- Add, view, edit and delete personal equipment.
- Filter equipment by type.
- Associate equipment with observation records.
- Users can access and manage only their own equipment.

### Observation journal

- Create, view, edit and delete observation records.
- Associate observations with celestial objects and personal equipment.
- Add observation dates, locations, notes and ratings.
- Upload multiple images to an observation.
- Browse uploaded images in an image gallery.
- View image metadata, including dimensions, format and file size.
- Filter observations by celestial object or object type.
- Users can access and manage only their own observations.

### Observation planner

- View planned observations in a monthly calendar.
- Schedule future observing sessions for celestial objects.
- Add notes to planned targets.
- Edit and delete personal targets.
- Navigate between calendar months.

### Additional functionality

- Role-based catalogue permissions using Django groups.
- REST API built with Django REST Framework, including public catalogue endpoints and authenticated observation access.
- Asynchronous image metadata extraction using Celery and Redis.
- Image validation for file format, validity and maximum upload size.
- Custom 404 and 500 error pages.

## 🛠️ Technologies

- **Python 3.14.3** – development environment
- **Django 6.1.2** – web framework
- **PostgreSQL** – relational database
- **Django REST Framework** – REST API
- **Celery** – asynchronous task processing
- **Redis** – Celery message broker
- **Cloudinary** – image and media storage
- **Pillow** – image processing and metadata extraction
- **HTML and CSS** – frontend
- **Gunicorn and Nginx** – production application server and web server
- **Amazon Web Services (AWS EC2)** – production hosting

The production environment uses Python 3.12.3.

## 📋 Requirements

To run the project locally, you will need:

- Python 3.14.3 (development environment; Python 3.12.3 is used in production)
- PostgreSQL
- pip
- A Cloudinary account for media storage
- A Redis instance for asynchronous task processing

## 🚀 Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Enjyu666/AstroJournalDjangoProject.git
```

### 2. Create and activate a virtual environment

Create the virtual environment:

```bash
python -m venv .venv
```

On Windows, activate it with:

```powershell
.venv\Scripts\activate
```

On Linux or macOS:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

Install the required Python packages:

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root, alongside `manage.py`.

The application reads its configuration and sensitive credentials from environment variables. The following is an example configuration:

```dotenv
DJANGO_SECRET_KEY=your_secret_key
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
DJANGO_CSRF_TRUSTED_ORIGINS=http://localhost:8000

DB_NAME=astro_journal_advanced
DB_USER=your_postgresql_user
DB_PASSWORD=your_postgresql_password
DB_HOST=127.0.0.1
DB_PORT=5432

REDIS_USERNAME=default
REDIS_PASSWORD=your_redis_password
REDIS_HOST=your_redis_host
REDIS_PORT=your_redis_port

CLOUDINARY_URL=cloudinary://API_KEY:API_SECRET@CLOUD_NAME
```

Replace the example values with your own credentials and configuration.

**Important:** Keep your actual `.env` file private. It contains sensitive information and must not be committed to GitHub. The example above contains placeholders only.

### 5. Configure PostgreSQL

Install PostgreSQL and make sure the database server is running.

Create a database and a PostgreSQL user with permission to access it. The database connection is configured through the environment variables described above.

The database and user must exist before running migrations.

### 6. Apply database migrations and load the initial catalogue

Run the migrations:

```bash
python manage.py migrate
```

Load the initial catalogue:

```bash
python manage.py loaddata objects.json
```

The included fixture populates a fresh database with the 16 initial celestial objects used by the application.

### 7. Create an administrator account

Run:

```bash
python manage.py createsuperuser
```

Follow the prompts to create an administrator account.

### 8. Configure user groups

Create the following group through the Django administration panel:

- `Catalogue Editors`

Configure the appropriate catalogue permissions for this group.

The `Catalogue Viewers` group is created automatically when a user is created. New registered users are automatically assigned to this group.

### 9. Start the development server

Run:

```bash
python manage.py runserver
```

Open the local development address shown in the terminal in your browser.

## ⚙️ Additional Configuration

### Cloudinary

AstroJournal uses Cloudinary to store uploaded media files, including profile pictures and observation images.

Create a Cloudinary account and configure the `CLOUDINARY_URL` environment variable with your account credentials.

### Redis and Celery

Celery processes image metadata extraction asynchronously, while Redis acts as its message broker.

Configure the Redis connection variables in `.env` using credentials for a Redis instance you can access.

For asynchronous image processing during development, start a Celery worker in a separate terminal:

```bash
celery -A ExamProject worker --loglevel=info --pool=solo
```

Keep the Celery worker running in that terminal while using the application.

A running Celery worker and an available Redis connection are required for asynchronous image metadata extraction. Without them, images can still be uploaded and stored, but their metadata (dimensions, format and file size) will not be extracted.

### Testing

The project includes automated Django tests covering application functionality, access restrictions, ownership and custom validation logic.

Run the test suite with:

```bash
python manage.py test
```

## ☁️ Deployment

AstroJournal is deployed on an Amazon EC2 instance running Ubuntu.

The production setup uses:

- Nginx as the web server and reverse proxy.
- Gunicorn to run the Django application.
- PostgreSQL for database storage.
- Celery and Redis for asynchronous tasks.
- Cloudinary for uploaded media.

**Live application:** [http://13.53.201.222](http://13.53.201.222)

The production database contains the populated catalogue. A fresh local database can be populated using the included `objects.json` fixture.

Environment-specific settings and credentials are configured separately from the source code.

## 📜 Notes

- A PostgreSQL database and user must be created before running migrations.
- The initial catalogue can be loaded using the included fixture after migrations have been applied.
- Cloudinary and Redis require their own accounts or configured instances.
- Uploaded media is stored using Cloudinary rather than the local filesystem.
- Never commit secret keys, database passwords, API credentials or the `.env` file to version control.