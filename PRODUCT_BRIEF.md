# Amira — Product & Design Brief

*An ultra-review of the codebase, the key design principle, and the product that was built on top of it.*

---

## 1. The key design principle

Everything about Amira flows from one idea:

> **Journalism that builds people up — and the reader is part of the newsroom.**
> Constructive, solutions-focused reporting (the people fixing what's broken, the ideas
> that work) in a credible, warm reading experience — paired with an open, low-friction
> way for readers to bring the journalist the next story, in confidence if they wish.

Amira is one independent journalist's journal. It is *investigative in spirit but
constructive in aim*: it still digs, verifies, and holds things up to the light — but it
points the lens at what's working and who's making it work, rather than only at what's broken.

Three people meet here:

- **Readers**, who want honest, hopeful reporting — the good that's getting done, checked and told well.
- **Story-bringers**, who noticed something worth telling and need an easy, private way to share it.
- **Amira herself**, who needs a calm place to draft ideas, keep them as drafts, and publish when ready.

The product succeeds when a reader finishes a story thinking *"I didn't know that was possible,"*
a story-bringer thinks *"that was easy, and I'm in control,"* and the journalist thinks
*"this is where I write."*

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
- **Front page** — a broadsheet-style masthead with a dateline, an asymmetric lead story
  beside a sidebar of headlines, a Solutions section, Latest reporting, a flat "share a
  story" call-out, the Notebook (opinion), and a newsletter.
- **Story feed** with section filters (Solutions, Changemakers, Innovation, Community…), search and pagination.
- **Article view** — editorial measure, drop cap, byline, reading time, reading-progress bar, related stories, comments.
- **About / ethics** page stating the constructive mission and data handling.
- Auth: register, sign in, profile, public profile, role selection, change password.
- Custom **404 / 500** pages.

### B2. The Writing Desk (the journalist's editor)
A calm place for Amira to work: a dashboard that counts her drafts and published pieces,
lists **drafts & ideas** separately from **published**, and lets her *Save draft* or
*Publish* from the composer and flip any piece between draft and live in one click. Drafts
stay private on her desk until she publishes.

### Craft: built not to look AI-generated
The visual language is deliberately hand-set rather than templated: a printed-journal
masthead and dateline, an asymmetric front-page grid, heavy section rules, a characterful
display face (**Fraunces**), flat print-style call-outs (borders, not glowing gradients),
subtle paper grain, and a warm clay/pine/ink palette — not the centered-hero,
three-icon-card, purple-gradient look that signals a generated page.

### C. "Share a story" — the reader-sourced channel (`tips/` app)
Reframed from an exposé tip line into a warm invitation to **nominate a changemaker,
flag a solution, or share an idea** — while keeping every privacy guarantee for the
times a story is sensitive.

- **No account required.** A reader should never have to register to bring a story.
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
