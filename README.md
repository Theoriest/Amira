# AMIRA — Journalism that builds

**Amira** is a Django platform for an independent journalist doing *constructive,
solutions-focused* reporting — the people fixing what's broken, the ideas that work, and
how change actually happens. It pairs a warm, editorial reading experience with a
low-friction **"share a story"** channel (anonymous, no account, no IP logging) and a
**Writing Desk** where the journalist drafts ideas and publishes when ready.

> **Design principle:** *Journalism that builds people up — and the reader is part of the newsroom.*

📄 **Read [`PRODUCT_BRIEF.md`](PRODUCT_BRIEF.md)** for the full review, the design rationale,
the security posture, and the roadmap.

## 📋 What's included

**Reading experience (public)**
- A broadsheet-style **front page** (masthead + dateline, asymmetric lead + sidebar),
  section feed (Solutions, Changemakers, Innovation, Community…) with search + filters,
  and an editorial article view (drop cap, reading time, progress bar, related, comments).
- About / editorial-ethics page. Full light & dark theming, responsive to phone width.
- Hand-set editorial design (Fraunces display face, print-style rules, paper grain) —
  deliberately *not* a generic generated look.

**Writing Desk** (the journalist's editor)
- A dashboard of drafts vs. published, a composer with **Save draft / Publish**, and
  one-click publish/unpublish. Drafts stay private until published.

**"Share a story" channel** (`tips/` app)
- Public submission, **no account required**, **anonymous by default** — framed as
  nominating a changemaker or flagging a solution, with full privacy for sensitive stories.
- **Privacy by design:** no IP address, user-agent, or device fingerprint is ever stored.
- A one-time reference code lets readers **track what happens** without an account.
- Validated attachments and a submissions desk with a reader-safe status workflow.

**Accounts & API**
- Role-based users (reader / journalist / author / editor / admin), profiles, auth.
- DRF REST API with JWT (rotation + blacklist), throttling, filtering, pagination.

**See it in 30 seconds**
```bash
cp .env.example .env
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo       # demo journalist + stories + tips
python manage.py runserver       # open http://localhost:8000/
```

**Tests:** `python manage.py test` and `pytest api/` — 65 passing.

---

## 📋 Original project overview

Amira is a comprehensive platform that enables:
- **Investigative Journalists** to publish articles and receive investigation leads
- **Authors** to write and publish books with chapter-by-chapter progression
- **Readers** to engage with content, submit investigation requests, and upload supporting documents
- **Privacy-Preserving Features** for protecting informer identities

## 🎯 Phase 1 Deliverables

This phase establishes the foundation for the entire platform:

- ✅ Django project structure with environment-specific settings
- ✅ Extended CustomUser model with role-based access control
- ✅ Comprehensive user authentication system
- ✅ Docker & docker-compose setup for local development
- ✅ GitHub Actions CI/CD pipeline
- ✅ PostgreSQL configuration (ready for AWS RDS)
- ✅ Redis cache setup (ready for AWS ElastiCache)
- ✅ Logging and monitoring infrastructure

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Docker & Docker Compose (optional, for containerized setup)
- PostgreSQL 15+ (if not using Docker)
- Redis (if not using Docker)
- Git

### Setup Options

#### Option 1: Using Docker (Recommended)

```bash
# Clone the repository
git clone <repository-url>
cd Amira

# Create .env file
cp .env.example .env

# Start all services
docker-compose up -d

# Run migrations
docker-compose exec web python manage.py migrate

# Create superuser
docker-compose exec web python manage.py createsuperuser

# Access the application
# Django: http://localhost:8000
# Admin: http://localhost:8000/admin
```

#### Option 2: Local Setup (Development)

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Edit .env for local development (SQLite is default)
# No changes needed for basic setup

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Start development server
python manage.py runserver

# Access the application
# Django: http://localhost:8000
# Admin: http://localhost:8000/admin
```

## 📁 Project Structure

```
Amira/
├── Amira/                          # Main project folder
│   ├── settings/
│   │   ├── base.py                # Common settings
│   │   ├── development.py          # Development settings
│   │   ├── staging.py              # Staging settings
│   │   └── production.py           # Production settings
│   ├── urls.py                     # Main URL configuration
│   ├── wsgi.py                     # WSGI configuration
│   ├── asgi.py                     # ASGI configuration
│   └── __init__.py
├── user/                           # User app
│   ├── models.py                   # CustomUser model with roles
│   ├── views.py                    # Authentication views
│   ├── forms.py                    # User forms
│   ├── urls.py                     # User URLs
│   ├── admin.py                    # Admin customization
│   ├── signals.py                  # User signals
│   ├── tests.py                    # User tests
│   └── apps.py
├── Articles/                       # Articles app (from previous project)
│   ├── models.py                   # Article, Category, Comment models
│   ├── views.py                    # Article views
│   ├── forms.py                    # Article forms
│   ├── urls.py                     # Article URLs
│   ├── admin.py                    # Admin customization
│   ├── migrations/                 # Database migrations
│   ├── templates/                  # Article templates
│   ├── tests.py
│   └── apps.py
├── templates/                      # Project-level templates
├── static/                         # Static files (CSS, JS, images)
├── media/                          # User uploaded files
├── logs/                           # Application logs
├── manage.py                       # Django management script
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment variables template
├── .gitignore                      # Git ignore rules
├── Dockerfile                      # Docker container configuration
├── docker-compose.yml              # Docker compose configuration
├── .github/
│   └── workflows/
│       └── ci-cd.yml               # GitHub Actions CI/CD workflow
└── README.md                       # This file
```

## 🔧 Environment Configuration

### Development (.env)

```bash
DJANGO_SETTINGS_MODULE=Amira.settings.development
DEBUG=True
SECRET_KEY=your-development-secret-key
ALLOWED_HOSTS=localhost,127.0.0.1
```

### Production (.env.prod)

```bash
DJANGO_SETTINGS_MODULE=Amira.settings.production
DEBUG=False
SECRET_KEY=your-production-secret-key
ALLOWED_HOSTS=amira.example.com
USE_S3=True
AWS_STORAGE_BUCKET_NAME=amira-prod-storage
# ... additional production settings
```

See `.env.example` for all available options.

## 👤 User Roles

The platform supports 5 user roles with different permissions:

| Role | Permissions |
|------|-----------|
| **Reader** | Read articles, books, submit investigation requests, comment |
| **Journalist** | Create/edit articles, view investigation leads, moderate comments |
| **Author** | Create/edit books, manage chapters, view reader engagement |
| **Editor** | Moderate content, approve publications, manage users |
| **Admin** | Full system access, user management, system settings |

## 🗄️ Database Models

### CustomUser
Extended user model with:
- `user_role` - Role selection (reader, journalist, author, editor, admin)
- `bio` - User biography
- `avatar` - Profile picture
- `is_verified` - Email verification status
- `receive_notifications` - Email notification preference
- `profile_visibility` - Public/Private profile

### Article (from Articles app)
- `title` - Article title
- `slug` - URL-friendly title
- `content` - Article body (TinyMCE rich text)
- `author` - FK to CustomUser
- `status` - Draft/Published
- `visibility` - Public/Private/Role-specific
- `categories` - M2M with Category

### Category (from Articles app)
- `name` - Category name
- `slug` - URL-friendly name

### Comment (from Articles app)
- `article` - FK to Article
- `user` - FK to CustomUser
- `content` - Comment text

## 🔐 Security Features

- ✅ **CSRF Protection** - Enabled by default
- ✅ **XSS Prevention** - Django's template auto-escaping
- ✅ **SQL Injection Prevention** - ORM usage
- ✅ **Password Security** - Django's password validation
- ✅ **HTTPS Ready** - Security middleware configured
- ✅ **Environment Secrets** - Sensitive data in .env files
- ✅ **Permission System** - Role-based access control

## 🧪 Testing

### Run All Tests

```bash
pytest
```

### Run Specific Test File

```bash
pytest user/tests.py
pytest Articles/tests.py
```

### Run Tests with Coverage

```bash
pytest --cov=. --cov-report=html
```

### Run Linting Checks

```bash
black .           # Format code
isort .           # Sort imports
flake8 .          # Check PEP8
pylint **/models.py **/views.py  # Check common issues
```

## 📝 Common Commands

### Database Migrations

```bash
# Create new migration
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Show migration status
python manage.py showmigrations
```

### Admin Tasks

```bash
# Create superuser
python manage.py createsuperuser

# Change password
python manage.py changepassword username

# Clear cache
python manage.py clear_cache

# Collect static files
python manage.py collectstatic
```

### Development

```bash
# Run development server
python manage.py runserver

# Open Django shell
python manage.py shell

# View installed packages
pip list

# Export requirements
pip freeze > requirements.txt
```

## 🔄 Git Workflow

This project uses a branching strategy for organized development:

```bash
# Create feature branch from develop
git checkout develop
git pull origin develop
git checkout -b phase/1-foundation

# Make changes and commit
git add .
git commit -m "description of changes"

# Push to remote
git push origin phase/1-foundation

# Create Pull Request to develop
# After review and approval, merge to develop
# When phase complete, merge develop to main
```

## 📚 API Endpoints (Phase 1)

### Authentication
- `POST /user/register/` - User registration
- `POST /user/login/` - User login
- `POST /user/logout/` - User logout
- `GET /user/profile/` - View profile
- `POST /user/profile/` - Edit profile

### Articles (existing)
- `GET /articles/` - List articles
- `GET /articles/<slug>/` - Article detail
- `POST /articles/write/` - Create article
- `POST /articles/search/` - Search articles

## 🚢 Deployment

### Docker Build and Push

```bash
# Build Docker image
docker build -t amira:latest .

# Tag for Docker Hub
docker tag amira:latest yourusername/amira:latest

# Push to Docker Hub
docker push yourusername/amira:latest
```

### Kubernetes Deployment (Future)

Helm charts and Kubernetes manifests will be added in later phases.

## 📖 Documentation

- **Django Docs**: https://docs.djangoproject.com/
- **Django REST Framework**: https://www.django-rest-framework.org/
- **PostgreSQL**: https://www.postgresql.org/docs/
- **Redis**: https://redis.io/documentation
- **Docker**: https://docs.docker.com/

## 🤝 Contributing

1. Create a feature branch: `git checkout -b feature/your-feature`
2. Make your changes and commit: `git commit -am 'Add feature'`
3. Push to the branch: `git push origin feature/your-feature`
4. Submit a pull request

## 📞 Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Contact the development team

## 📄 License

This project is licensed under the MIT License - see LICENSE file for details.

## 🎯 Next Phase

**Phase 2: Articles Module Enhancement** (Starting after Phase 1 completion)

Topics to be covered:
- Enhanced article model with metadata
- Advanced filtering and search
- Article recommendations
- SEO optimization

---

**Phase 1 Status**: ✅ Complete
**Last Updated**: October 30, 2025
**Maintained by**: Development Team
