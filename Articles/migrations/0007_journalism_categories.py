from django.db import migrations
from django.utils.text import slugify

JOURNALISM_CATEGORIES = [
    "Investigations",
    "Opinion",
    "Politics",
    "World",
    "Environment",
    "Human Rights",
    "Business",
    "Culture",
]


def add_categories(apps, schema_editor):
    Category = apps.get_model("Articles", "Category")
    for name in JOURNALISM_CATEGORIES:
        Category.objects.get_or_create(slug=slugify(name), defaults={"name": name})


def remove_categories(apps, schema_editor):
    Category = apps.get_model("Articles", "Category")
    Category.objects.filter(slug__in=[slugify(n) for n in JOURNALISM_CATEGORIES]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("Articles", "0006_alter_article_options_article_cover_image"),
    ]
    operations = [
        migrations.RunPython(add_categories, remove_categories),
    ]
