"""
DRF Views for Amira API.
"""

from rest_framework import viewsets, status, permissions, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from django.contrib.auth import get_user_model
from Articles.models import Article, Category, Comment
from .serializers import (
    UserSerializer,
    UserRegistrationSerializer,
    ArticleSerializer,
    ArticleListSerializer,
    ArticleCreateUpdateSerializer,
    CategorySerializer,
    CommentSerializer,
)
from .permissions import IsAuthorOrReadOnly, IsEditor

User = get_user_model()


class UserViewSet(viewsets.ModelViewSet):
    """
    ViewSet for user management.
    
    list: Get all users
    create: Create new user (registration)
    retrieve: Get user detail
    update: Update user profile
    destroy: Delete user account
    """
    
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['username', 'email', 'first_name', 'last_name']
    ordering_fields = ['date_joined', 'username']
    ordering = ['-date_joined']
    
    def get_permissions(self):
        if self.action == 'create':
            permission_classes = [AllowAny]
        elif self.action in ['update', 'partial_update', 'destroy']:
            permission_classes = [IsAuthenticated]
        else:
            permission_classes = [permissions.IsAuthenticatedOrReadOnly]
        return [permission() for permission in permission_classes]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return UserRegistrationSerializer
        return UserSerializer
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def me(self, request):
        """Get current user profile."""
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def set_password(self, request, pk=None):
        """Change user password."""
        user = self.get_object()
        
        if user != request.user and not request.user.is_staff:
            return Response(
                {"detail": "You can only change your own password."},
                status=status.HTTP_403_FORBIDDEN
            )
        
        old_password = request.data.get('old_password')
        new_password = request.data.get('new_password')
        
        if not user.check_password(old_password):
            return Response(
                {"old_password": "Incorrect password."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user.set_password(new_password)
        user.save()
        return Response({"detail": "Password updated successfully."})


class CategoryViewSet(viewsets.ModelViewSet):
    """
    ViewSet for category management.
    
    list: Get all categories
    create: Create new category (editor only)
    retrieve: Get category detail
    """
    
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'description']
    lookup_field = 'slug'
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            permission_classes = [IsEditor]
        else:
            permission_classes = [permissions.IsAuthenticatedOrReadOnly]
        return [permission() for permission in permission_classes]
    
    @action(detail=True, methods=['get'])
    def articles(self, request, slug=None):
        """Get all articles in a category."""
        category = self.get_object()
        articles = category.articles.filter(status='published')
        serializer = ArticleListSerializer(articles, many=True)
        return Response(serializer.data)


class CommentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for comment management.
    
    list: Get all comments for an article
    create: Create new comment
    update: Update own comment
    destroy: Delete own comment
    """
    
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['article']
    ordering = ['-created_at']
    
    def get_queryset(self):
        return Comment.objects.all()
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ArticleViewSet(viewsets.ModelViewSet):
    """
    ViewSet for article management.
    
    list: Get all published articles
    create: Create new article (authenticated)
    retrieve: Get article detail
    update: Update own article
    destroy: Delete own article
    search: Search articles
    by_category: Get articles by category
    """
    
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly]
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ['status', 'visibility']
    search_fields = ['title', 'content', 'description']
    ordering_fields = ['created_at', 'title']
    ordering = ['-created_at']
    lookup_field = 'slug'
    
    def get_queryset(self):
        if self.request.user.is_authenticated:
            # Show user's own drafts + all published articles
            if self.request.user.is_staff:
                return Article.objects.all()
            return Article.objects.filter(
                status='published'
            ) | Article.objects.filter(author=self.request.user)
        # Show only published articles for anonymous users
        return Article.objects.filter(status='published')
    
    def get_serializer_class(self):
        if self.action == 'list':
            return ArticleListSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return ArticleCreateUpdateSerializer
        return ArticleSerializer
    
    def perform_create(self, serializer):
        # serializer.create() already handles setting the author from request.user
        serializer.save()
    
    @action(detail=True, methods=['get'])
    def comments(self, request, slug=None):
        """Get all comments for this article."""
        article = self.get_object()
        comments = article.comments.all()
        serializer = CommentSerializer(comments, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def search(self, request):
        """Search articles by title, content, or excerpt."""
        query = request.query_params.get('q', '')
        articles = self.get_queryset()
        
        if query:
            articles = articles.filter(
                title__icontains=query
            ) | articles.filter(
                content__icontains=query
            ) | articles.filter(
                excerpt__icontains=query
            )
        
        serializer = ArticleListSerializer(articles, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_category(self, request):
        """Get articles by category slug."""
        category_slug = request.query_params.get('category')
        articles = self.get_queryset()
        
        if category_slug:
            articles = articles.filter(categories__slug=category_slug)
        
        serializer = ArticleListSerializer(articles, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def publish(self, request, slug=None):
        """Publish an article (change status to published)."""
        article = self.get_object()
        
        if article.author != request.user and not request.user.is_staff:
            return Response(
                {"detail": "You can only publish your own articles."},
                status=status.HTTP_403_FORBIDDEN
            )
        
        article.status = 'published'
        article.save()
        serializer = self.get_serializer(article)
        return Response(serializer.data)
