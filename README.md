Deployed at : https://workshop-inventory-app.thankfulforest-0e7d67fc.polandcentral.azurecontainerapps.io/

Main Dashboard is visible to all users coming to the site. Functionalities are different for registered users, based on
assigned role. (Explanation below refer "## Table of Contents")

Super user/pass: admin/admin

Manager user: Manager/man123456  (can log in admin)

Normal user (Mechanic/Technician): test1/test123456

This super user is needed for setting roles of REGISTERED users, from the admin panel

Admin panel : https://workshop-inventory-app.thankfulforest-0e7d67fc.polandcentral.azurecontainerapps.io/admin/

# Workshop Inventory & Repair Management App

A Django web application for managing workshop equipment, inventory, suppliers, stock movements, and equipment repairs.

The application provides a centralized system for tracking workshop resources, monitoring stock levels, recording maintenance activities, managing users and permissions, and identifying equipment that requires attention.

---

## Table of Contents

1. [Features](#features)
2. [Technology Stack](#technology-stack)
3. [Project Structure](#project-structure)
4. [Database Design and Relationships](#database-design-and-relationships)
5. [Authentication and Permissions](#authentication-and-permissions)
6. [Forms and Validation](#forms-and-validation)
7. [REST API](#rest-api)
8. [Asynchronous Tasks](#asynchronous-tasks)
9. [Installation and Local Setup](#installation-and-local-setup)
10. [Environment Variables](#environment-variables)
11. [Running the Application](#running-the-application)
12. [Running Tests](#running-tests)
13. [Static and Media Files](#static-and-media-files)
14. [Deployment Configuration](#deployment-configuration)

---

## Features

- **Dashboard:** Displays equipment statistics, stock quantities, low-stock items, open repairs, suppliers, and maintenance costs.
- **Equipment management:** Create, view, update, and delete equipment records.
- **Category management:** Organize equipment into categories.
- **Stock management:** Record incoming and outgoing stock movements and automatically update equipment quantities.
- **Stock validation:** Prevent stock quantities from becoming negative.
- **Supplier management:** Maintain supplier information and associate multiple suppliers with equipment.
- **Repair management:** Record equipment problems, repair progress, assigned technicians, completion dates, and repair costs.
- **Low-stock monitoring:** Identify equipment whose quantity falls below its minimum stock threshold.
- **Notifications:** Create low-stock notification records using a background task.
- **User accounts:** Registration, login, logout, and profile management.
- **Role-based permissions:** Separate permissions for Workshop Managers and Technicians.
- **REST API:** Authenticated and permission-protected equipment listing endpoint.
- **Form validation:** Custom validation and user-friendly error messages.
- **Responsive interface:** Shared navigation, reusable templates, and responsive page layouts.
- **Custom error pages:** Custom 404 and 500 templates.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Programming language |
| Django 6.1.2 | Web framework |
| Django REST Framework | REST API |
| PostgreSQL 18 | Relational database |
| Celery | Asynchronous task processing |
| Redis | Celery message broker and result backend |
| psycopg | PostgreSQL database adapter |
| python-dotenv | Environment variable management |
| HTML | Page structure |
| CSS / Bootstrap | Interface styling |
| Git and GitHub | Version control |

### Requirements

- Python 3.14
- PostgreSQL 18 or a compatible PostgreSQL version
- pip
- Git
- Redis for asynchronous task execution outside local eager mode

---

## Project Structure

The project is divided into five Django applications, each with a separate responsibility.

| Application | Responsibility |
|---|---|
| `dashboard` | Main dashboard, workshop statistics, shared layout, navigation, and error pages |
| `inventory` | Equipment, categories, stock movements, low-stock notifications, and equipment API |
| `maintenance` | Repair records, repair status, costs, and assigned technicians |
| `suppliers` | Supplier information and supplier management |
| `accounts` | User registration, authentication, and user profiles |

The main Django project configuration is located in `config/`.

Important project files include:

- `config/settings.py` – Django settings and environment configuration.
- `config/urls.py` – Main URL configuration.
- `config/celery.py` – Celery application configuration.
- `inventory/serializers.py` – Equipment API serializer.
- `inventory/permissions.py` – API permission rules.
- `inventory/tasks.py` – Asynchronous inventory tasks.

---

## Database Design and Relationships

The application uses PostgreSQL and Django ORM.

The database contains the following main models:

| Model | Application | Purpose |
|---|---|---|
| `Category` | inventory | Equipment categories |
| `Equipment` | inventory | Workshop equipment and stock information |
| `StockMovement` | inventory | Incoming and outgoing stock records |
| `LowStockNotification` | inventory | Notifications about equipment with insufficient stock |
| `RepairRecord` | maintenance | Equipment repair and maintenance records |
| `Supplier` | suppliers | Supplier information |
| `Profile` | accounts | Additional information for a registered user |
| `User` | Django built-in | Authentication and user account information |

### One-to-one relationship

**User ↔ Profile**

The `Profile` model extends Django's built-in `User` model through a `OneToOneField`.

Each user has one profile, and each profile belongs to one user.

The profile stores additional information such as phone number and position without modifying Django's built-in authentication model.

### Many-to-one relationships

The project contains the following foreign-key relationships:

1. **Category → Equipment**

   One category can contain multiple equipment records. Each equipment record belongs to one category.

2. **Equipment → StockMovement**

   One equipment item can have multiple stock movement records. Each stock movement belongs to one equipment item.

3. **Equipment → RepairRecord**

   One equipment item can have multiple repair records. Each repair record refers to one equipment item.

These relationships are implemented using Django `ForeignKey` fields.

### Many-to-many relationships

The project contains two many-to-many relationships:

1. **Equipment ↔ Supplier**

   An equipment item can have multiple suppliers, and one supplier can supply multiple equipment items.

   This relationship allows the application to associate several suppliers with the same equipment and reuse a supplier across different equipment records.

2. **RepairRecord ↔ User**

   A repair record can have multiple assigned technicians, and one technician can be assigned to multiple repair records.

   This relationship is used to manage technician assignments for maintenance activities.

These relationships are implemented using Django `ManyToManyField` fields.

### Relationship overview

```text
Category
   |
   | One-to-Many
   |
Equipment
   | \
   |  \ Many-to-Many
   |   \
   |   Supplier
   |
   | One-to-Many
   |
StockMovement

Equipment
   |
   | One-to-Many
   |
RepairRecord
   |
   | Many-to-Many
   |
User (Technicians)

User
   |
   | One-to-One
   |
Profile
```

**Note:** The `Profile` model is an extension of the built-in `User` model through a one-to-one relationship. The two are therefore treated as one user model for the exam's model-counting requirement.

---

## Authentication and Permissions

The application supports both public and private sections.

### Initial Administrator Setup

You can do this later, but keep in mind that usergroups can be changed only in the admin panel.
A superuser must be created manually after applying the database migrations.

Run the following command:

```powershell
python manage.py createsuperuser
```

Follow the prompts to provide a username, email address, and password.

The superuser account has full administrative privileges and can access the Django administration panel:

```text
http://127.0.0.1:8000/admin/
```

**Only a superuser should manage user groups and permissions through the Django administration panel.**

From the admin panel, the superuser can:

- View and manage registered users.
- Assign users to the Workshop Managers or Technicians groups.
- Change group memberships.
- Manage group permissions.

### User Registration and Default Group

Users can register through the public registration page.

After successful registration:

- A Django User account is created.
- An associated Profile is created.
- The new user is automatically assigned to the Technicians group.

Newly registered users do not receive administrator privileges and cannot manage user groups.

### Creating and Updating Groups

Before assigning users to groups, create or update the predefined groups by running:

```powershell
python manage.py setup_groups
```

This command creates the following groups with their configured permissions:

- **Workshop Managers**
- **Technicians**

The superuser can then assign registered users to the appropriate group through the Django admin panel.
### Authentication features

- User registration.
- User login.
- User logout.
- User profile management.
- Automatic assignment of newly registered users to the Technicians group.

The application uses Django's built-in authentication system and extends the built-in User model through the `Profile` model.

### User groups

Two groups are configured through the `setup_groups` management command.

**Workshop Managers**

Managers have permissions to manage workshop data, including inventory, maintenance, and suppliers.

**Technicians**

Technicians have permissions to view relevant inventory information and manage repair records according to their assigned permissions.

The groups and their permissions can also be inspected through the Django administration site.

To create or update the groups and their permissions, run:

```powershell
python manage.py setup_groups
```

To assign a user to a group, open the Django admin site and edit that user's group membership.

---

## Forms and Validation

The project includes seven application forms:

| Form | Purpose |
|---|---|
| `RegisterForm` | User registration |
| `ProfileForm` | User profile updates |
| `CategoryForm` | Category creation and editing |
| `EquipmentForm` | Equipment creation and editing |
| `StockMovementForm` | Recording incoming and outgoing stock |
| `RepairRecordForm` | Creating and updating repair records |
| `SupplierForm` | Supplier creation and editing |

Validation is implemented in forms and models where appropriate.

Examples include:

- Preventing stock quantities from becoming negative.
- Validating required fields.
- Checking email uniqueness during registration.
- Restricting stock movements according to available quantities.
- Using read-only or disabled fields where appropriate.
- Providing user-friendly validation messages.
- Requiring confirmation before deleting records.

---

## REST API

The project includes a RESTful API endpoint implemented with Django REST Framework.

### Equipment list endpoint

```text
GET /api/equipment/
```

The endpoint returns equipment information using the `EquipmentSerializer`.

The serializer includes equipment details, category information, supplier names, and relevant stock information.

### Permissions

The API requires:

- An authenticated user.
- The appropriate Django `view_equipment` permission.

The endpoint uses a custom permission class based on Django REST Framework's `DjangoModelPermissions`.

---

## Asynchronous Tasks

The project uses Celery for background task processing.

The inventory application contains a task named:

```python
check_low_stock
```

This task checks equipment quantities against their minimum stock thresholds and creates low-stock notification records when necessary.

The task is triggered after a stock movement has been successfully saved.

### Local development

For local development, the project uses Celery eager mode by default:

```dotenv
CELERY_TASK_ALWAYS_EAGER=True
```

In eager mode, tasks execute immediately in the application process. This makes local testing possible without running a Redis server or a separate Celery worker.

### Production or asynchronous execution

For actual asynchronous execution, configure Redis and set:

```dotenv
CELERY_TASK_ALWAYS_EAGER=False
```

Start a Celery worker in a separate process:

```bash
celery -A config worker --loglevel=info
```

The Redis broker and result backend must be accessible to the application and the Celery worker.

---

## Installation and Local Setup

The following instructions describe how to run the project on a fresh Windows development environment using PowerShell.

### 1. Clone the repository

```powershell
git clone https://github.com/PMM1313/DjangoBasicExam.git
cd DjangoBasicExam
```

If you already have the project locally, open its root directory instead.

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell prevents script execution, activate the environment using the appropriate execution policy for your machine.

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure PostgreSQL

Install and start PostgreSQL.

Create a database user and database for the application. Open the PostgreSQL command-line interface as a database administrator and execute:

```sql
CREATE USER workshop_user WITH PASSWORD 'your_database_password';
CREATE DATABASE workshop_db OWNER workshop_user;
```

Use a password of your choice and enter the same password in the `.env` file in the next step.

### 5. Configure environment variables

Create a `.env` file in the project root.

You can start by copying the example file:

```powershell
Copy-Item .env.example .env
```

Open `.env` and update its values to match your local environment.

See the [Environment Variables](#environment-variables) section for the required configuration.

**Never commit your actual `.env` file or database credentials to GitHub.**

### 6. Apply database migrations

```powershell
python manage.py migrate
```

This creates the database tables using the project's migration files.

### 7. Configure user groups and permissions

```powershell
python manage.py setup_groups
```

This creates the Workshop Managers and Technicians groups and configures their permissions.

### 8. Create an administrator account

```powershell
python manage.py createsuperuser
```

Follow the prompts to create your administrator account.

### 9. Run the application

```powershell
python manage.py runserver
```

Open the application in your browser:

http://127.0.0.1:8000/

The Django administration site is available at:

http://127.0.0.1:8000/admin/

---

## Environment Variables

The project uses `python-dotenv` to load configuration from a `.env` file.

The following variables are used:

| Variable | Description | Example |
|---|---|---|
| `SECRET_KEY` | Django secret key | A generated secret key |
| `DEBUG` | Enables or disables debug mode | `True` locally |
| `ALLOWED_HOSTS` | Hosts allowed to serve the application | `127.0.0.1,localhost` |
| `DB_NAME` | PostgreSQL database name | `workshop_db` |
| `DB_USER` | PostgreSQL username | `workshop_user` |
| `DB_PASSWORD` | PostgreSQL password | Your database password |
| `DB_HOST` | PostgreSQL host | `127.0.0.1` |
| `DB_PORT` | PostgreSQL port | `5432` |
| `CELERY_BROKER_URL` | Redis broker URL | `redis://localhost:6379/0` |
| `CELERY_RESULT_BACKEND` | Celery result backend URL | `redis://localhost:6379/0` |
| `CELERY_TASK_ALWAYS_EAGER` | Executes tasks immediately when enabled | `True` |

### Example `.env` configuration

```dotenv
SECRET_KEY=replace-with-a-generated-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

DB_NAME=workshop_db
DB_USER=workshop_user
DB_PASSWORD=your_database_password
DB_HOST=127.0.0.1
DB_PORT=5432

CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
CELERY_TASK_ALWAYS_EAGER=True
```

Generate a Django secret key with:

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Copy the generated value into `SECRET_KEY`.

For deployment, set `DEBUG=False`, configure the production `ALLOWED_HOSTS`, use secure credentials, and configure the Redis connection.

---

## Running the Application

After completing the installation:

1. Start PostgreSQL.
2. Activate the virtual environment.
3. Start the Django development server:

```powershell
python manage.py runserver
```

4. Open http://127.0.0.1:8000/ in your browser.
5. Register a user account or log in with an existing account.
6. Use the dashboard and navigation menu to access the application features.

### Suggested initial data setup

For a fresh database:

1. Create equipment categories.
2. Add suppliers.
3. Create equipment records.
4. Associate suppliers with equipment.
5. Record stock movements.
6. Create repair records.
7. Assign technicians to repair records.

Stock quantities are managed through stock movements rather than being edited directly through the equipment form.

---

## Running Tests

The project includes automated tests for application functionality, authentication, permissions, forms, views, API behavior, and custom inventory logic.

Run the complete test suite:

```powershell
python manage.py test
```

To run tests for an individual application:

```powershell
python manage.py test inventory
python manage.py test maintenance
python manage.py test suppliers
python manage.py test accounts
python manage.py test dashboard
```

The current test suite contains **47 automated tests**.

---

## Static and Media Files

The project configures separate locations for static and media files.

- `STATIC_URL` – URL prefix for static files.
- `STATICFILES_DIRS` – Additional static file directories.
- `STATIC_ROOT` – Destination for collected static files.
- `MEDIA_URL` – URL prefix for uploaded media.
- `MEDIA_ROOT` – Directory for uploaded media.

For deployment, collect static files using:

```powershell
python manage.py collectstatic --noinput
```

The production hosting platform must be configured to serve collected static files and uploaded media appropriately.

---

## Deployment Configuration

The project is configured to use environment variables and PostgreSQL, making it suitable for deployment to a cloud hosting platform.

Before deployment:

1. Create a production PostgreSQL database.
2. Configure all required environment variables.
3. Set `DEBUG=False`.
4. Configure `ALLOWED_HOSTS` for the production domain.
5. Configure Redis for Celery.
6. Set `CELERY_TASK_ALWAYS_EAGER=False`.
7. Configure a separate Celery worker process.
8. Apply database migrations:

```bash
python manage.py migrate
```

9. Collect static files:

```bash
python manage.py collectstatic --noinput
```

10. Configure the hosting platform to run Django through its production WSGI server.
11. Verify that registration, authentication, permissions, inventory operations, repairs, and API functionality work on the deployed application.

The deployed application should use the same code and configuration as the submitted GitHub repository.

---

## Development Notes

When modifying the project:

Create new migrations after changing models:

```powershell
python manage.py makemigrations
```

Apply migrations:

```powershell
python manage.py migrate
```

Run Django's system checks:

```powershell
python manage.py check
```

Run the automated tests:

```powershell
python manage.py test
```

---

## License and Project Information

This project was developed as an individual Django Advanced course examination project for SoftUni.

The application demonstrates Django model relationships, authentication, permissions, validated forms, class-based views, Django REST Framework, asynchronous task processing, PostgreSQL integration, automated testing, and environment-based configuration.