# Makers Market

A Django 5.2 multi-vendor eCommerce application with role-based vendor and buyer workflows, MariaDB as its default database, session carts, transactional checkout, clean invoice emails, verified reviews, and expiring password-reset links.

## Included functionality

- Buyer/vendor registration with validated passwords and unique email addresses.
- Login, one-hour sessions, POST-only logout, and password recovery.
- Vendor store CRUD and product CRUD with owner-only direct-URL enforcement.
- Public active-product catalogue, search, and store filtering.
- Buyer session cart with quantity updates, removal, and stock limits.
- Atomic checkout, inventory decrement, order history, and invoice email.
- Verified and unverified buyer reviews with author-only editing/deletion.
- MariaDB environment configuration and `mysqlclient` dependency.
- Responsive styling, accessible form errors, CSRF protection, and empty states.
- 50 automated tests plus documented browser verification.

The project ships with **no demo data and no database file**. All store, product, order, and review data is created through application functionality. Migrations and Django's post-migrate hook create only required system records and Buyers/Vendors groups.

## Setup and run

The commands below are for a manual local installation; Docker is not used. After publishing this source to its own public GitHub repository, paste that repository's HTTPS address when the first command prompts for it. The project is cloned and entered **before** creating the virtual environment.

```bash
read -p "Paste this project's public GitHub repository URL: " REPO_URL
git clone "$REPO_URL" makers_market
cd makers_market
python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On Windows PowerShell, clone and enter the folder first, then create and activate the environment with:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 1. Install MariaDB manually (Ubuntu/Debian example)

```bash
sudo apt update
sudo apt install mariadb-server libmariadb-dev pkg-config python3-dev build-essential
sudo systemctl enable --now mariadb
sudo mariadb
```

For another operating system, install MariaDB Server with its official native installer, start the service, and open the MariaDB monitor. No container service is required.

### 2. Create the empty database and application user

Run this SQL in the MariaDB monitor. Replace `Choose-a-long-unique-password` with your own password, then use exactly that password in `.env`.

```sql
CREATE DATABASE makers_market
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
CREATE USER 'makers_user'@'localhost'
  IDENTIFIED BY 'Choose-a-long-unique-password';
GRANT ALL PRIVILEGES ON makers_market.*
  TO 'makers_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

The database is intentionally empty at this point. Django creates the schema in the migration step.

### 3. Configure environment variables

```bash
cp .env.example .env
```

Open `.env` and update at least these entries:

```text
SECRET_KEY=your-own-long-random-secret
DB_NAME=makers_market
DB_USER=makers_user
DB_PASSWORD=Choose-a-long-unique-password
DB_HOST=localhost
DB_PORT=3306
```

`.env` is loaded by `settings.py` and excluded from Git. The default `ENGINE` is `django.db.backends.mysql`, which connects to MariaDB through `mysqlclient`; SQLite is not the application default.

### 4. Migrate, create an administrator, and run

```bash
python manage.py makemigrations --check --dry-run
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/`. Django admin is at `http://127.0.0.1:8000/admin/`. A superuser is optional for the storefront and is created only when you run the command above.

## Email configuration

Development uses Django's console email backend. Checkout invoices and reset links are printed in the terminal running `runserver`, so no real email or credentials are needed.

For real delivery, update `.env` with your SMTP provider's values:

```text
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.example.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-smtp-username
EMAIL_HOST_PASSWORD=your-smtp-password
EMAIL_USE_TLS=True
EMAIL_USE_SSL=False
DEFAULT_FROM_EMAIL=no-reply@your-domain.example
```

Do not commit `.env`. The invoice email contains only the order number, date, item lines, total, and a thank-you message; it does not include model representations, SQL, CSRF values, or other debug information.

## Automated tests

With the virtual environment active:

```bash
python manage.py test --settings=makers_market.test_settings
```

`makers_market/test_settings.py` is an explicit **test-only** isolated SQLite override, with an in-memory database and fast password hasher. It allows tests to run without altering your MariaDB data. Normal `runserver` and `migrate` commands still use MariaDB. To run the suite against a configured MariaDB server instead, omit `--settings` and ensure the database user can create a test database.

Additional checks:

```bash
python manage.py check
python manage.py makemigrations --check --dry-run --settings=makers_market.test_settings
python manage.py collectstatic --noinput --settings=makers_market.test_settings
```

See `docs/testing.md` for results and browser coverage.

## Project structure

```text
makers_market/
├── makers_market/
│   ├── settings.py          # MariaDB default, email, sessions, static/media
│   ├── test_settings.py     # isolated automated-test override only
│   └── urls.py
├── marketplace/
│   ├── migrations/
│   ├── static/marketplace/
│   ├── templates/marketplace/
│   ├── tests/
│   ├── cart.py              # session cart behaviour
│   ├── decorators.py        # group + permission guards
│   ├── emails.py            # clean invoice and reset messages
│   ├── forms.py             # validated input
│   ├── models.py            # stores, products, orders, reviews, tokens
│   ├── signals.py           # role permissions after migration
│   ├── urls.py              # named routes
│   └── views.py             # MVT request handling
├── Planning/                # requirements, UI, security, failure plan, diagrams
├── docs/testing.md
├── research_answers.md
├── .env.example
├── .gitignore
├── manage.py
├── readme.md
└── requirements.txt
```

## GitHub publication

The project needs its own public repository. Follow `github_publishing.md` to publish it and create `ecommerce.txt` with the resulting real URL. No repository address has been fabricated in this source package.

## Development and production note

The included settings are intended for the coursework's local development environment. Before deployment, use a strong private secret, `DEBUG=False`, correctly restricted hosts, HTTPS and secure cookies, production WSGI/ASGI serving, controlled media storage, database backups, and monitored SMTP delivery. No payment gateway is included; checkout records orders and updates stock but does not charge a card.
