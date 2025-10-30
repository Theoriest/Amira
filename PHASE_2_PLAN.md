# PHASE 2: Frontend & API Development Plan

**Date:** October 30, 2025  
**Status:** Planning & Setup  
**Branch:** phase/2-frontend

---

## 🎯 PHASE 2 OBJECTIVES

### Primary Goals
1. **Build Responsive Frontend** - User-facing HTML templates
2. **Implement REST API** - Django REST Framework endpoints
3. **Complete User Workflows** - Authentication, profiles, articles
4. **Admin Interface** - Content management dashboard

### Success Criteria
- ✅ All templates rendering correctly
- ✅ REST API fully documented
- ✅ User authentication working end-to-end
- ✅ Article CRUD operations functional
- ✅ Tests passing (70%+ coverage)
- ✅ Responsive design (mobile/tablet/desktop)

---

## 📊 PHASE 2 BREAKDOWN

### Part A: Frontend Templates (Weeks 1-2)
**Effort:** 40 hours  
**Priority:** HIGH

#### 1. Base Template & Layout (8 hours)
- [ ] Create `templates/base.html`
- [ ] Implement Bootstrap 5 responsive grid
- [ ] Navigation bar with user menu
- [ ] Footer with links
- [ ] CSS organization
- [ ] Static files configuration
- [ ] Font/icon setup (FontAwesome)

**Files to Create:**
```
templates/
├── base.html              (Main layout)
├── partials/
│   ├── navbar.html       (Navigation)
│   ├── footer.html       (Footer)
│   └── messages.html     (Flash messages)
static/
├── css/
│   ├── style.css         (Custom styles)
│   └── bootstrap-custom.css
├── js/
│   └── main.js           (App logic)
└── img/
    └── logo.png
```

#### 2. User Templates (12 hours)
- [ ] Registration page (`user/register.html`)
- [ ] Login page (`user/login.html`)
- [ ] Logout confirmation
- [ ] Profile page (`user/profile.html`)
- [ ] Profile edit page (`user/profile_edit.html`)
- [ ] Password change page
- [ ] User dashboard
- [ ] User list (public profiles)

**Workflow:**
```
User → Register → Email Verification → Login → Dashboard
          ↓
      Profile Edit → Preferences → Notifications
```

#### 3. Article Templates (16 hours)
- [ ] Article list page (`articles/list.html`)
- [ ] Article detail page (`articles/detail.html`)
- [ ] Article creation page (`articles/create.html`)
- [ ] Article edit page (`articles/edit.html`)
- [ ] Article search page (`articles/search.html`)
- [ ] Category filter page
- [ ] Comment section
- [ ] Draft/published status UI

**Features:**
```
Articles List
├── Search bar
├── Category filter
├── Sort options (new, trending, popular)
├── Article cards (title, author, date, excerpt)
└── Pagination

Article Detail
├── Full content
├── Author info
├── Comments section
├── Related articles
└── Share buttons
```

#### 4. Admin Templates (4 hours)
- [ ] Admin dashboard
- [ ] Content moderation
- [ ] User management
- [ ] Analytics overview

---

### Part B: REST API Implementation (Weeks 2-3)
**Effort:** 30 hours  
**Priority:** HIGH

#### 1. DRF Serializers (8 hours)
- [ ] UserSerializer (CustomUser)
- [ ] ArticleSerializer
- [ ] CategorySerializer
- [ ] CommentSerializer
- [ ] NestedSerializers for relationships

**File:** `api/serializers.py`

```python
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['id', 'username', 'email', 'full_name', 'user_role', 'bio', 'avatar']

class ArticleSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    comments = CommentSerializer(many=True, read_only=True)
    
    class Meta:
        model = Article
        fields = ['id', 'title', 'slug', 'content', 'author', 'created_at', 'status']
```

#### 2. API Endpoints (12 hours)
Create viewsets for all models:

```
Users API:
GET    /api/users/                    - List all users
POST   /api/users/                    - Create user (register)
GET    /api/users/{id}/               - User detail
PUT    /api/users/{id}/               - Update profile
DELETE /api/users/{id}/               - Delete user

Articles API:
GET    /api/articles/                 - List articles
POST   /api/articles/                 - Create article (authenticated)
GET    /api/articles/{id}/            - Article detail
PUT    /api/articles/{id}/            - Update article
DELETE /api/articles/{id}/            - Delete article
GET    /api/articles/{id}/comments/   - Article comments
POST   /api/articles/{id}/comments/   - Add comment

Categories API:
GET    /api/categories/               - List categories
GET    /api/categories/{id}/          - Category detail
GET    /api/categories/{id}/articles/ - Articles in category

Authentication API:
POST   /api/auth/login/               - Login (JWT token)
POST   /api/auth/logout/              - Logout
POST   /api/auth/register/            - Register
POST   /api/auth/refresh/             - Refresh token
```

**Files to Create:**
```
api/
├── __init__.py
├── serializers.py        (8 hours)
├── views.py              (8 hours)
├── urls.py               (2 hours)
├── filters.py            (2 hours)
└── permissions.py        (2 hours)
```

#### 3. Authentication & Permissions (10 hours)
- [ ] JWT token authentication
- [ ] Custom permission classes
  - IsAuthorOrReadOnly
  - IsEditor
  - IsJournalist
- [ ] Token refresh mechanism
- [ ] Login/logout endpoints
- [ ] User registration endpoint
- [ ] Email verification flow

**Features:**
```
Authentication Flow:
1. User registers → Email sent
2. User verifies email → Account activated
3. User logs in → JWT token returned
4. User uses token → Access protected endpoints
5. Token expires → User refreshes token
```

---

### Part C: Advanced Features (Week 4)
**Effort:** 20 hours  
**Priority:** MEDIUM

#### 1. Search & Filtering (6 hours)
- [ ] Full-text search articles
- [ ] Filter by category
- [ ] Filter by author
- [ ] Filter by date range
- [ ] Filter by status
- [ ] Search pagination
- [ ] Search highlighting

#### 2. Notifications System (6 hours)
- [ ] Email on comment reply
- [ ] Email on article publish
- [ ] In-app notifications
- [ ] Notification preferences
- [ ] Notification history

#### 3. Social Features (4 hours)
- [ ] Like/favorite articles
- [ ] Article sharing
- [ ] Follow users (optional)
- [ ] User activity feed

#### 4. Admin Dashboard (4 hours)
- [ ] Analytics overview
- [ ] Recent activities
- [ ] User management
- [ ] Content moderation

---

### Part D: Testing & Optimization (Week 4)
**Effort:** 15 hours  
**Priority:** HIGH

#### 1. Frontend Testing (6 hours)
- [ ] Template rendering tests
- [ ] Form validation tests
- [ ] User authentication flow tests
- [ ] Article CRUD tests
- [ ] Search functionality tests
- [ ] 70%+ coverage goal

#### 2. API Testing (6 hours)
- [ ] Endpoint response tests
- [ ] Permission tests
- [ ] Authentication tests
- [ ] Serializer tests
- [ ] Edge case testing

#### 3. Performance (3 hours)
- [ ] Database query optimization
- [ ] Template caching
- [ ] Static file caching
- [ ] API response time optimization

---

## 📁 PROJECT STRUCTURE (Phase 2)

```
Amira/
├── templates/
│   ├── base.html
│   ├── partials/
│   │   ├── navbar.html
│   │   ├── footer.html
│   │   └── messages.html
│   ├── user/
│   │   ├── register.html
│   │   ├── login.html
│   │   ├── profile.html
│   │   └── profile_edit.html
│   ├── Articles/
│   │   ├── list.html
│   │   ├── detail.html
│   │   ├── create.html
│   │   └── edit.html
│   └── admin/
│       ├── dashboard.html
│       └── moderation.html
│
├── static/
│   ├── css/
│   │   ├── bootstrap.min.css
│   │   ├── style.css
│   │   └── responsive.css
│   ├── js/
│   │   ├── bootstrap.bundle.min.js
│   │   ├── main.js
│   │   └── api-client.js
│   ├── img/
│   │   └── logo.png
│   └── fonts/
│       └── fontawesome/
│
├── api/
│   ├── __init__.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   ├── filters.py
│   ├── permissions.py
│   └── tests/
│       ├── test_users.py
│       ├── test_articles.py
│       └── test_auth.py
│
├── user/
│   ├── templates/
│   │   └── (user app templates)
│   └── tests.py (enhanced)
│
└── Articles/
    ├── templates/
    │   └── (article app templates)
    └── tests.py (enhanced)
```

---

## 🛠️ TECHNOLOGY STACK (Phase 2)

### Frontend Framework
- **Bootstrap 5** - Responsive design
- **FontAwesome 6** - Icons
- **jQuery 3.6** (optional) - DOM manipulation
- **Axios** - API calls

### Backend Framework
- **Django REST Framework 3.14** - API
- **djangorestframework-simplejwt** - JWT auth
- **django-cors-headers** - CORS support
- **django-filter** - Advanced filtering

### Testing
- **pytest-django** - Django testing
- **pytest-factoryboy** - Fixtures
- **responses** - Mock HTTP
- **faker** - Test data

### Documentation
- **drf-spectacular** - OpenAPI 3.0 schema
- **drf-yasg** - Swagger UI

---

## 📋 IMPLEMENTATION CHECKLIST

### Week 1: Templates
- [ ] Base template with Bootstrap
- [ ] Navigation and footer
- [ ] User authentication templates
- [ ] User profile templates
- [ ] CSS and styling

### Week 2: API & More Templates
- [ ] DRF serializers
- [ ] API endpoints
- [ ] Article templates
- [ ] Search and filter
- [ ] Comment system

### Week 3: Auth & Features
- [ ] JWT authentication
- [ ] Permission classes
- [ ] Email notifications
- [ ] Social features
- [ ] Advanced searches

### Week 4: Testing & Polish
- [ ] Unit tests (frontend)
- [ ] API tests
- [ ] Integration tests
- [ ] Performance optimization
- [ ] Documentation

---

## 📈 SUCCESS METRICS

### Code Coverage
- Target: 70%+ code coverage
- Unit tests: 100+ test cases
- Integration tests: 30+ test cases

### Performance
- Page load time: < 2 seconds
- API response time: < 500ms
- Database queries optimized: < 5 queries per view

### User Experience
- Mobile responsive: 100%
- Form validation: Complete
- Error handling: Comprehensive
- Loading states: Implemented

### Documentation
- API documentation: 100%
- Code comments: Key functions
- README updated
- Deployment guide updated

---

## 🚀 DEPLOYMENT CHECKLIST (Phase 2)

Before going live:
- [ ] All tests passing
- [ ] Code coverage > 70%
- [ ] Performance optimized
- [ ] Security audit completed
- [ ] API documented
- [ ] Admin panel tested
- [ ] Email notifications working
- [ ] Static files collected
- [ ] Database migrations ready
- [ ] Environment variables documented

---

## 📅 TIMELINE

| Week | Focus | Hours | Status |
|------|-------|-------|--------|
| 1 | Templates (User & Base) | 20 | Not Started |
| 2 | API & Article Templates | 20 | Not Started |
| 3 | Auth & Features | 20 | Not Started |
| 4 | Testing & Polish | 15 | Not Started |
| **Total** | **Complete Phase 2** | **75** | **🚀 READY** |

---

## 🎯 DELIVERABLES (Phase 2)

- ✅ 15+ HTML templates
- ✅ 12+ REST API endpoints
- ✅ JWT authentication system
- ✅ Permission-based access control
- ✅ Search and filtering
- ✅ 100+ API test cases
- ✅ Complete API documentation
- ✅ Responsive design (mobile-first)
- ✅ Email notification system
- ✅ Admin dashboard

---

## 🔗 DEPENDENCIES

### New Packages to Install
```
djangorestframework==3.14.0
djangorestframework-simplejwt==5.5.1
django-cors-headers==4.3.1
django-filter==23.5
drf-spectacular==0.27.0
drf-yasg==1.21.7
```

Add to `requirements.txt` and rebuild Docker image.

---

## 📝 NEXT STEPS

1. **Install new dependencies**
   ```bash
   pip install -r requirements.txt
   docker-compose build
   ```

2. **Create API app**
   ```bash
   python manage.py startapp api
   ```

3. **Create templates directory**
   ```bash
   mkdir -p templates/{user,Articles,partials,admin}
   ```

4. **Start with base template**
   - Create `templates/base.html`
   - Add Bootstrap and CSS

5. **Begin API implementation**
   - Create serializers
   - Create viewsets
   - Create URLs

---

## ✅ STATUS

**Phase 1:** ✅ Complete  
**Phase 2:** 🚀 Starting Now

**Let's build Phase 2!**
