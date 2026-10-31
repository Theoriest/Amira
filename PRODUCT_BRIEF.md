# Amira — Product & Design Brief

*An ultra-review of the codebase, the key design principle, and the product that was built on top of it.*

---

## 1. The key design principle

Everything about Amira flows from one idea:

> **The writing is the product, and the source is sacred.**
> A credible, warm reading experience that earns trust — paired with a confidential
> channel that lets ordinary people hand a journalist the truth without risking themselves.

Amira is one independent journalist's platform. Two audiences meet here:

- **Readers**, who want honest investigative reporting and clear-eyed opinion — and a reason to trust it.
- **Sources**, who know something the public deserves to know and need a safe way to say it.

The product succeeds when a reader finishes a story thinking *"I trust this,"* and a source
reaches the contact page thinking *"I can do this safely."*

---

## 2. What the review found (starting state)

The repository had a **strong backend foundation but no usable product on top of it**,
plus leftover code from a previous cybersecurity project it was forked from.

**Solid foundations (kept):**
- Django 5.2 with clean split settings (base / development / staging / production).
- `CustomUser` with roles, UUID PKs, good indexes, and privacy fields.
- A DRF API with JWT auth, throttling, pagination, and filtering.
- Docker, CI/CD, Celery, Redis, S3, SES and Sentry all wired up.

**Problems found and fixed:**
| Area | Issue | Resolution |
|---|---|---|
| Article views | Referenced `request.user.user_type` and `soc` / `non_soc` roles that don't exist on the model — every write/category path would crash. | Rewrote against the real `user_role` / `is_content_creator()` model. |
| Templates | `user` views rendered `user/login.html`, `user/profile.html`, etc. that **did not exist** — the whole auth UI 500'd. | Built a complete, cohesive template system. |
| Frontend | No base layout, no landing page, no navigation — effectively no UI. | Built a full editorial design system + every page. |
| Categories | Seeded with cybersecurity topics ("Network Security", "Incident Response"…). | Reseeded with journalism sections (Investigations, Opinion, Politics, World…). |
| JWT | `BLACKLIST_AFTER_ROTATION = True` without the `token_blacklist` app installed — rotation would fail. | Added the app + migrations. |
| `add_category` | `get_or_create(name__iexact=…)` would raise on create. | Corrected to a safe filter-then-create. |
| Static | `STATICFILES_DIRS` pointed at a missing folder. | Created `static/` with the design system. |

**The biggest gap:** the README promised *"privacy-preserving features for protecting
informer identities"* and *"readers submit investigation requests"* — **none of it existed.**
That is the heart of the concept, so it became the heart of this build.

---

## 3. What was built

### A. An editorial design system (`static/css/amira.css`)
A warm "paper" palette, an ember-red accent (courage, the red thread of a story), and a
news-grade type pairing — **Newsreader** for headlines and article body, **Inter** for UI.
Full light/dark theming, responsive to phone width, and progressive-enhancement JS (the site
works with JavaScript off).

### B. The reading experience (audience-facing)
- **Landing page** — hero, featured story, latest grid, an opinion strip, a confidential-channel banner, newsletter.
- **Story feed** with category filters, search and pagination.
- **Article view** — centered measure, drop cap, byline, reading time, a reading-progress bar, related stories, and threaded comments.
- **About / ethics** page stating the editorial standards and data handling.
- Auth: register, sign in, profile, public profile, role selection, change password.
- Custom **404 / 500** pages.

### C. The confidential tips channel — *the core principle, realized* (`tips/` app)
This is the feature that makes Amira *Amira*.

- **No account required.** A source should never have to register to reach a journalist.
- **Privacy by design:** the model deliberately stores **no IP address, no user-agent, no device fingerprint**. (See `tips/models.py` — the omission is the feature.)
- **Anonymous by default.** Contact details are optional; "Do not contact me" is the default choice.
- **A one-time reference code** (`AMR-XXXX-XXXX`, from `secrets`, no ambiguous characters) lets a source **track their tip's status without an account** — and we deliberately keep no way to recover it for them.
- **Safety guidance up front** — Tor, Signal/Proton, metadata hygiene — shown *before* they type.
- **Validated attachments** (type + size) for supporting documents.
- A **newsroom inbox** for the journalist (status workflow, source-safe public notes, links a tip to the story it produced).

### D. Developer experience
- `python manage.py seed_demo` — a journalist account plus realistic stories and tips, so the platform looks alive instantly.
- Every page verified end-to-end (see §5).

---

## 4. Security posture ("secure in all ways")

| Layer | Status |
|---|---|
| Source anonymity | ✅ No IP/UA logging on tips; anonymous by default; unguessable tracking codes; `@never_cache` on tip views. |
| CSRF / XSS | ✅ Django CSRF on every form; auto-escaping templates. (Article HTML is author-authored via TinyMCE — see hardening note below.) |
| AuthZ | ✅ Tips inbox and composer gated on `is_content_creator()`; edit gated to author/admin. |
| Transport | ✅ Production settings enforce HTTPS, HSTS, secure cookies. |
| Uploads | ✅ Extension + size validation on tip attachments. |
| API | ✅ JWT with rotation + blacklist (now correctly installed), throttling, scoped permissions. |

**Recommended hardening before launch (documented, not yet done):**
1. **Sanitise author HTML** with `bleach`/`nh3` on save — defence in depth against stored XSS from the rich-text editor.
2. **Offer a Tor onion service** and a published **PGP key / SecureDrop** for the highest-risk sources.
3. **Rate-limit tip submission** (per-session/Turnstile) to resist spam without logging identities.
4. **Strip attachment metadata** server-side (EXIF/author fields) to protect sources from themselves.
5. Rotate the committed dev `SECRET_KEY` / TinyMCE key; set `ALLOWED_HOSTS` per environment.

---

## 5. Verified

All key routes render **HTTP 200** and the full source journey works end-to-end
(anonymous submit → one-time reference code → status tracking), confirmed with the Django test
client and real browser screenshots:

```
GET  /                      200   POST /tips/  (anonymous)     200  → AMR-code issued
GET  /articles/             200   POST /tips/track/            200  → status shown
GET  /articles/<slug>/      200   GET  /tips/inbox/            200  (journalist)
GET  /tips/ (submit)        200   GET  /articles/write/        200
GET  /user/login|register/  200   POST comment                 200
```

`python manage.py check` → **0 issues**.

---

## 6. Roadmap — ideas the product would benefit from

**Next (high value):**
- Finish the hardening checklist in §4.
- **Email verification + password reset** (SES is already configured).
- **Newsletter** actually wired to a provider; the signup UI already exists.
- **Draft/preview** workflow and scheduled publishing for the journalist.

**Soon:**
- **Reader-supported funding** (one-off + membership) — the model has no owner to please; readers are the business model.
- **Series / dossiers** grouping related investigations into a narrative.
- **SecureDrop or onion-service** integration for the most sensitive leads.
- Audio versions / "listen to this story," and better share cards (OpenGraph).

**Later (the original vision's long tail):**
- **Authors & books** with chapter-by-chapter publishing (named in the original README).
- Full-text search (Postgres FTS / Meilisearch).
- Moderation tooling for comments.

---

*Built as a complete, running product on the existing Django foundation — not a mockup.
Run `./setup.sh` (or `docker-compose up`), then `python manage.py seed_demo`, and open `/`.*
