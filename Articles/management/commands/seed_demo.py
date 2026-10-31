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
        "title": "The teenager who turned a dumpsite into a garden that feeds a street",
        "cats": ["Changemakers", "Community"],
        "desc": "Everyone complained about the rubbish on the corner. One 17-year-old picked up a spade — and a hundred neighbours followed.",
        "body": """<p>For years the empty lot on Mwangi Street was where the neighbourhood's problems piled up — literally. Then a teenager decided she'd had enough.</p>
<p>She started alone, on a Saturday, with a borrowed wheelbarrow. By the third weekend, forty neighbours were showing up with gloves.</p>
<h2>How it actually got done</h2>
<p>The trick, she says, wasn't the digging. It was a shared WhatsApp group, a rota pinned to a tree, and refusing to wait for permission that was never going to come.</p>
<blockquote>"People kept telling me someone should fix it. I just decided I was someone."</blockquote>
<p>Today the plot grows spinach, kale and tomatoes that go home with whoever shows up to weed. Three other streets have asked her how to copy it.</p>""",
    },
    {
        "title": "Why I'm writing about what works — on purpose",
        "cats": ["Opinion"],
        "desc": "Naming problems is the easy part. The harder, more useful job is showing the way through.",
        "body": """<p>People sometimes ask why Amira leans toward hope. It isn't because I look away from what's hard. It's because I've learned that despair is rarely the whole truth.</p>
<p>For every broken thing, someone, somewhere, is quietly fixing a piece of it. Those people deserve the oxygen of attention as much as any scandal does.</p>
<h2>Constructive isn't soft</h2>
<p>Holding up a solution and checking whether it actually holds up is just as rigorous as any exposé — and far more useful to the person reading at their kitchen table.</p>""",
    },
    {
        "title": "The clinic that cut waiting times by two-thirds — with no new money",
        "cats": ["Solutions", "Innovation"],
        "desc": "A rural health centre was drowning. A nurse's whiteboard, not a grant, turned it around.",
        "body": """<p>The waiting room used to fill before sunrise. Some patients waited nine hours. Many simply gave up and went home sick.</p>
<p>What changed wasn't a new building or a donor cheque. It was a nurse who redrew how patients flowed through the day.</p>
<h2>The fix, in three moves</h2>
<p>Triage at the door, appointments staggered by text, and the sickest seen first regardless of when they arrived. Average waits fell from six hours to under two.</p>
<blockquote>"We didn't need more. We needed to stop wasting what we had."</blockquote>
<p>Two neighbouring districts are now trialling the same whiteboard system.</p>""",
    },
    {
        "title": "A town that beat its plastic problem by paying kids to collect it",
        "cats": ["Environment", "Solutions"],
        "desc": "A simple swap — bottles for school supplies — cleared the beaches and filled the classrooms.",
        "body": """<p>The coastline used to disappear under plastic after every high tide. The council had tried fines, signs and shame. Nothing stuck.</p>
<p>Then a teacher proposed something almost too simple: let children trade collected bottles for pencils, books and exam fees.</p>
<h2>Why it worked</h2>
<p>It turned a chore into an economy. Within a year the beach was clearing itself, and attendance at the local school climbed too.</p>""",
    },
    {
        "title": "Meet the retirees teaching a whole village to read — one porch at a time",
        "cats": ["Community", "Culture"],
        "desc": "No funding, no classroom, no fuss. Just four grandparents, some old chairs, and endless patience.",
        "body": """<p>Every evening, four porches on the same lane turn into classrooms. The teachers are in their seventies. The students range from eight to eighty.</p>
<p>They started because one of them couldn't bear that her neighbour still signed forms with a thumbprint. Two years on, that neighbour reads the newspaper aloud to the group.</p>""",
    },
]

TIPS = [
    {"subject": "A nurse who fixed our clinic's queues", "message": "Our local clinic used to have all-day waits. One of the nurses completely changed how it runs and now it's so much faster. People should know about her.", "category": "solution", "urgency": "routine", "contact_method": "signal", "contact_detail": "@hopeful_reader", "status": "investigating", "status_note": "Thank you — I'm reaching out to the clinic this week. This is exactly the kind of story I love to tell."},
    {"subject": "Kids cleaning the beach for school supplies", "message": "A teacher near us set up a scheme where children swap plastic bottles for pencils and books. The beach is spotless now.", "category": "changemaker", "urgency": "routine", "contact_method": "none", "contact_detail": "", "status": "published", "status_note": "Your story became a published piece. Thank you for sending it my way."},
    {"subject": "Grandparents running reading classes", "message": "Some older folks on my street teach reading in the evenings for free. It's quietly changing lives here.", "category": "community", "urgency": "routine", "contact_method": "none", "contact_detail": "", "status": "received", "status_note": ""},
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
                "bio": "Independent journalist writing about what works — the people solving hard problems, and how change actually happens.",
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
                    cat, _ = Category.objects.get_or_create(
                        slug=slugify(cat_name), defaults={"name": cat_name})
                    article.categories.add(cat)

        for data in TIPS:
            Tip.objects.get_or_create(subject=data["subject"], defaults=data)

        self.stdout.write(self.style.SUCCESS(
            f"Seeded {Article.objects.count()} stories and {Tip.objects.count()} tips."
        ))
