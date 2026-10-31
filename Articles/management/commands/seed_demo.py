"""
Seed Amira with a demo journalist and a handful of stories and tips so the
platform looks alive in development and demos.

    python manage.py seed_demo
"""

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils.text import slugify

from Articles.models import Article, Category
from tips.models import Tip

User = get_user_model()

STORIES = [
    {
        "title": "The county's missing millions",
        "cats": ["Investigations", "Politics"],
        "desc": "Public records show a water project was paid for twice. Nobody can say where the second payment went.",
        "body": """<p>For eighteen months, residents of the valley waited for taps that never ran. The money, on paper, had been spent — not once, but twice.</p>
<p>Our review of more than 400 pages of procurement records, obtained through public-records requests and shared by a source inside the county office, points to a pattern that auditors missed.</p>
<h2>What the documents show</h2>
<p>Two invoices, issued eleven days apart, carry nearly identical line items. Both were approved. Both were paid.</p>
<blockquote>"We were told the project was fully funded," one engineer said. "We just never saw the second tranche arrive on site."</blockquote>
<p>The county declined to comment on specific payments but said it "takes the stewardship of public funds seriously."</p>""",
    },
    {
        "title": "Why I keep reporting on the things no one wants printed",
        "cats": ["Opinion"],
        "desc": "An independent press isn't a luxury. It's the difference between a rumour and a reckoning.",
        "body": """<p>People ask why I bother. The stories are hard, the pushback is real, and the pay is thin. Here is my answer.</p>
<p>When institutions grow comfortable, they stop expecting to be asked questions. That comfort is exactly where harm hides.</p>
<h2>The job is simple, even when it isn't easy</h2>
<p>Find out what's true. Tell people plainly. Protect those who took a risk to help you. Repeat.</p>""",
    },
    {
        "title": "The river that runs three colours",
        "cats": ["Environment", "Investigations"],
        "desc": "Factories upstream deny dumping. The water downstream tells a different story.",
        "body": """<p>By late afternoon the river turns the colour of weak tea. By evening, something closer to rust.</p>
<p>We took samples over six weeks. An independent lab found heavy metals well above the legal threshold.</p>
<h2>Following the discharge</h2>
<p>The trail leads to a cluster of plants that share a single outflow — and a single, expired permit.</p>""",
    },
    {
        "title": "What the new labour law really changes",
        "cats": ["World", "Business"],
        "desc": "Stripped of the jargon, here's who gains, who loses, and who hoped you wouldn't read the fine print.",
        "body": """<p>The bill is 212 pages long. Most of what matters is in three of them.</p>
<p>Here's the plain-language version, clause by clause, with the parts that changed between the draft and the vote.</p>""",
    },
    {
        "title": "A week inside the shelter that refuses to turn anyone away",
        "cats": ["Human Rights", "Culture"],
        "desc": "They have twelve beds and a hundred reasons to be full. They make it work anyway.",
        "body": """<p>The sign on the door says 'Open'. The volunteers mean it more literally than most.</p>
<p>For a week, I watched a small team hold a safety net together with almost nothing — and learned why they won't stop.</p>""",
    },
]

TIPS = [
    {"subject": "Procurement irregularities at the county office", "message": "I work in finance and I've seen invoices approved that shouldn't have been. Happy to share documents if you can keep me out of it.", "category": "corruption", "urgency": "timely", "contact_method": "signal", "contact_detail": "@valley_source", "status": "investigating", "status_note": "Thank you — this is now an active investigation. I won't publish anything that could point back to you."},
    {"subject": "Something's wrong with the river", "message": "The water by the industrial park changes colour in the evenings. People are getting sick.", "category": "environment", "urgency": "urgent", "contact_method": "none", "contact_detail": "", "status": "published", "status_note": "Your tip led directly to a published story. Thank you for speaking up."},
    {"subject": "Tip about local housing contracts", "message": "There may be a conflict of interest in how the new housing contracts were awarded.", "category": "corruption", "urgency": "routine", "contact_method": "none", "contact_detail": "", "status": "received", "status_note": ""},
]


class Command(BaseCommand):
    help = "Seed demo content for Amira"

    def handle(self, *args, **options):
        journalist, created = User.objects.get_or_create(
            username="amira",
            defaults={
                "email": "amira@example.com",
                "first_name": "Amira",
                "last_name": "Noor",
                "user_role": "journalist",
                "is_verified": True,
                "bio": "Independent investigative journalist. I report on power and accountability — and I protect the people who help me do it.",
                "location": "Nairobi",
            },
        )
        if created:
            journalist.set_password("demo-pass-change-me")
            journalist.save()
            self.stdout.write(self.style.SUCCESS("Created journalist 'amira' (password: demo-pass-change-me)"))

        for data in STORIES:
            slug = slugify(data["title"])
            article, made = Article.objects.get_or_create(
                slug=slug,
                defaults={
                    "title": data["title"],
                    "description": data["desc"],
                    "content": data["body"],
                    "author": journalist,
                    "status": "published",
                    "visibility": "public",
                },
            )
            if made:
                for cat_name in data["cats"]:
                    cat = Category.objects.filter(slug=slugify(cat_name)).first()
                    if cat:
                        article.categories.add(cat)

        for data in TIPS:
            Tip.objects.get_or_create(subject=data["subject"], defaults=data)

        self.stdout.write(self.style.SUCCESS(
            f"Seeded {Article.objects.count()} stories and {Tip.objects.count()} tips."
        ))
