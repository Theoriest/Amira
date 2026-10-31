"""Tests for the Articles reading experience and composer."""

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from Articles.models import Article, Category, Comment

User = get_user_model()


class ArticlesTests(TestCase):
    def setUp(self):
        self.journalist = User.objects.create_user(
            username="article_tester", email="article@example.com",
            password="articlepassword", user_role="journalist",
            first_name="Test", last_name="Reporter",
        )
        self.reader = User.objects.create_user(
            username="reader1", email="reader1@example.com",
            password="readerpassword", user_role="reader",
        )
        self.category, _ = Category.objects.get_or_create(
            slug="investigations", defaults={"name": "Investigations"})
        self.article = Article.objects.create(
            title="How the water money vanished",
            content="Detailed reporting on the missing funds...",
            description="A short standfirst.",
            author=self.journalist, status="published", visibility="public",
        )
        self.article.categories.add(self.category)

    def test_home_page(self):
        resp = self.client.get(reverse("home"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "How the water money vanished")

    def test_article_listing(self):
        resp = self.client.get(reverse("articles:article_list"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "How the water money vanished")

    def test_article_detail(self):
        resp = self.client.get(reverse("articles:article_detail", args=[self.article.slug]))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "How the water money vanished")

    def test_category_filter(self):
        resp = self.client.get(reverse("articles:category_articles", args=[self.category.slug]))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "How the water money vanished")

    def test_search(self):
        Article.objects.create(
            title="Encryption and the newsroom", content="On keeping sources safe...",
            author=self.journalist, status="published", visibility="public",
        )
        resp = self.client.get(reverse("articles:article_list") + "?q=encryption")
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Encryption and the newsroom")
        self.assertNotContains(resp, "How the water money vanished")

    def test_journalist_can_publish(self):
        self.client.login(username="article_tester", password="articlepassword")
        resp = self.client.post(reverse("articles:write_article"), {
            "title": "A new investigation", "description": "d",
            "content": "Body of the new investigation",
            "categories": [self.category.id], "status": "published", "visibility": "public",
        })
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(Article.objects.filter(title="A new investigation").exists())

    def test_reader_cannot_publish(self):
        self.client.login(username="reader1", password="readerpassword")
        resp = self.client.get(reverse("articles:write_article"))
        self.assertEqual(resp.status_code, 302)  # redirected away

    def test_authenticated_comment(self):
        self.client.login(username="reader1", password="readerpassword")
        resp = self.client.post(
            reverse("articles:article_detail", args=[self.article.slug]),
            {"content": "A thoughtful comment."},
        )
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(Comment.objects.filter(article=self.article, user=self.reader).exists())

    def test_reading_time_property(self):
        self.assertGreaterEqual(self.article.reading_time, 1)
