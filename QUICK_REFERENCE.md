# 🚀 Quick Reference Guide

## Essential Commands

### Setup & Installation
```bash
# Docker setup (Recommended)
docker-compose up -d
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py createsuperuser

# Local setup
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

### Database
```bash
python manage.py makemigrations [app_name]
python manage.py migrate
python manage.py showmigrations
python manage.py dbshell
python manage.py dumpdata > backup.json
python manage.py loaddata backup.json
```

### Testing
```bash
make test                 # Run all tests
make test-cov            # Run with coverage
pytest user/tests.py     # Specific file
pytest -k test_login     # Specific test
```

### Code Quality
```bash
make lint               # Check code style
make format             # Format code
black .                 # Auto-format
isort .                 # Sort imports
flake8 .                # Check PEP8
```

### Development
```bash
make run               # Start dev server
make shell             # Django shell
make superuser         # Create admin user
make static            # Collect static files
make clean             # Remove cache
```

### Docker
```bash
docker-compose up -d          # Start
docker-compose down           # Stop
docker-compose logs -f web    # View logs
docker-compose exec web bash  # Access shell
make docker-test              # Run tests in Docker
```

## Important URLs

| URL | Purpose |
|-----|---------|
| http://localhost:8000 | Application |
| http://localhost:8000/admin | Admin panel |
| http://localhost:8000/user/register | Register |
| http://localhost:8000/user/login | Login |
| http://localhost:8000/articles | Articles |

## User Roles

| Role | Can Do |
|------|--------|
| **Reader** | Read content, comment, submit requests |
| **Journalist** | Create articles, manage investigations |
| **Author** | Write books, manage chapters |
| **Editor** | Moderate content, approve posts |
| **Admin** | Full system access |

## File Locations

| Item | Location |
|------|----------|
| Settings | `Amira/settings/*.py` |
| User app | `user/` |
| Articles app | `Articles/` |
| Templates | `templates/` |
| Static files | `static/` |
| Media uploads | `media/` |
| Logs | `logs/amira.log` |
| Tests | `*/tests.py` |

## Environment Variables

```bash
DJANGO_SETTINGS_MODULE=Amira.settings.development
DEBUG=True
SECRET_KEY=your-secret-key
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
DB_ENGINE=django.db.backends.sqlite3
DB_NAME=db.sqlite3

# Cache/Redis (optional)
REDIS_URL=redis://localhost:6379/0

# Email (optional)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
```

## API Endpoints (Phase 1)

```
Authentication
POST   /user/register/           - Register user
POST   /user/login/              - Login user
POST   /user/logout/             - Logout user
GET    /user/profile/            - View profile
POST   /user/profile/            - Update profile
GET    /user/profile/<username>/ - View user profile

Articles
GET    /articles/                - List articles
GET    /articles/<slug>/         - Article detail
POST   /articles/write/          - Create article
GET    /articles/search/         - Search articles
POST   /articles/<id>/comment/   - Add comment
```

## Deployment Quick Commands

```bash
# AWS Setup
aws s3 mb s3://amira-prod-storage

# Docker build
docker build -t amira:latest .
docker tag amira:latest [ECR]/amira:latest
docker push [ECR]/amira:latest

# Kubernetes (future)
kubectl apply -f deployment.yaml
```

## Security Checklist

- ✅ CSRF protection enabled
- ✅ XSS prevention enabled
- ✅ SQL injection prevention (ORM)
- ✅ Password hashing with Django
- ✅ Role-based access control
- ✅ HTTPS ready
- ✅ Environment secrets (.env)
- ✅ Security headers configured

## Troubleshooting

```bash
# Port already in use
lsof -ti:8000 | xargs kill -9

# Clear cache
python manage.py clear_cache

# Reset database
rm db.sqlite3
python manage.py migrate

# Check environment
python manage.py check

# View logs
tail -f logs/amira.log
```

## Useful Links

- [Django Docs](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [PostgreSQL Docs](https://www.postgresql.org/docs/)
- [Docker Docs](https://docs.docker.com/)
- [AWS Documentation](https://docs.aws.amazon.com/)

## Team Contacts & Resources

**Documentation Files:**
- `README.md` - Overview and setup
- `DEVELOPMENT.md` - Development guide
- `DEPLOYMENT.md` - AWS deployment
- `PHASE_1_SUMMARY.md` - Phase 1 details

**Key Files:**
- `requirements.txt` - Dependencies
- `.env.example` - Environment template
- `manage.py` - Django CLI
- `docker-compose.yml` - Docker setup

---

**Last Updated**: October 30, 2025
**Version**: 1.0
