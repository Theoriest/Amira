from django.db import migrations
from django.utils.text import slugify

# Sections for a constructive / solutions-focused journal.
NEW_SECTIONS = [
    "Solutions",
    "Changemakers",
    "Innovation",
    "Community",
    "Environment",
    "Culture",
    "World",
    "Opinion",  # the "Notebook" — Amira's own view
]


def add_sections(apps, schema_editor):
    Category = apps.get_model("Articles", "Category")
    for name in NEW_SECTIONS:
        Category.objects.get_or_create(slug=slugify(name), defaults={"name": name})


def noop(apps, schema_editor):
    pass


class Migration(migrations.Migration):
    dependencies = [
        ("Articles", "0007_journalism_categories"),
    ]
    operations = [
        migrations.RunPython(add_sections, noop),
    ]
