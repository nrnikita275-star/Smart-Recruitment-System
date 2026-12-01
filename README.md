# Smart Recruitment System

A web-based recruitment platform built using Python and Django to streamline the recruitment process and connect candidates with companies.

## Features

- Candidate registration and login
- Company registration and login
- Job posting and job listing
- Resume upload
- Job applications and application tracking
- Candidate and company dashboards
- Interview scheduling and status tracking
- Notifications
- Admin dashboard

## Technology Stack

- **Backend:** Python, Django
- **Frontend:** HTML, CSS
- **Database:** SQLite
- **Environment Management:** python-dotenv

## Project Structure

```text
project-srm/
├── smartrecruitment/
│   ├── migrations/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── settings.py
├── manage.py
├── requirements.txt
├── .env.example
└── .gitignore
```

## Installation and Setup

1. Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd YOUR_PROJECT_FOLDER
```

2. Create a virtual environment:

```bash
python -m venv venv
```

3. Activate the virtual environment:

Windows:

```powershell
venv\Scripts\activate
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Create a `.env` file in the project root using `.env.example` as a template.

Configure your environment variables:

```env
DJANGO_SECRET_KEY=your-secret-key
DJANGO_DEBUG=True
```

Generate your own Django secret key. Never share or commit your `.env` file.

6. Apply database migrations:

```bash
python manage.py migrate
```

7. Start the development server:

```bash
python manage.py runserver
```

8. Open the application:

```text
http://127.0.0.1:8000/
```

## Database

This project uses SQLite for local development. The database file is generated locally when migrations are applied.

## Security

- Secret keys are loaded through environment variables.
- Environment files are excluded from Git.
- Debug mode should be disabled in production.

## Author

Nikita Rathod

Python Developer | B.Sc. Information Technology Student