from django.db import models
from django.contrib.auth import get_user_model
from django.utils.text import slugify
from django.utils import timezone
import uuid

User = get_user_model()

class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name_plural = 'categories'

class Article(models.Model):
    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('published', 'Published'),
    )
    
    VISIBILITY_CHOICES = (
        ('public', 'Public'),
        ('soc', 'SOC Only'),
        ('non_soc', 'Non-SOC Only'),
        ('private', 'Private'),
    )
    
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    content = models.TextField(default="")
    description = models.TextField(max_length=500, blank=True, default="", help_text="Short description displayed in article cards")
    cover_image = models.ImageField(
        upload_to='articles/covers/%Y/%m/', null=True, blank=True,
        help_text="Lead image shown on cards and at the top of the story."
    )
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='articles')
    categories = models.ManyToManyField('Category', related_name='articles')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='draft')
    visibility = models.CharField(max_length=10, choices=VISIBILITY_CHOICES, default='public')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def save(self, *args, **kwargs):
        if not self.slug:
            # Create a base slug from the title
            base_slug = slugify(self.title)
            
            # Check if the slug exists
            if Article.objects.filter(slug=base_slug).exists():
                # If it does, append a UUID to make it unique
                self.slug = f"{base_slug}-{uuid.uuid4().hex[:6]}"
            else:
                self.slug = base_slug
        
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.title

    @property
    def reading_time(self):
        """Estimated minutes to read, based on ~200 words per minute."""
        import re
        words = len(re.sub(r"<[^>]+>", " ", self.content or "").split())
        return max(1, round(words / 200))

    class Meta:
        ordering = ['-created_at']

class Comment(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Comment by {self.user.username} on {self.article.title}"
