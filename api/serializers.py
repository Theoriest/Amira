"""
DRF Serializers for Amira API.
"""

from rest_framework import serializers
from django.contrib.auth import get_user_model
from Articles.models import Article, Category, Comment

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Serializer for CustomUser model."""
    
    full_name = serializers.CharField(source='get_full_name', read_only=True)
    is_journalist = serializers.SerializerMethodField()
    is_author = serializers.SerializerMethodField()
    is_editor = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name', 'full_name',
            'user_role', 'bio', 'avatar', 'website', 'twitter', 'linkedin',
            'is_verified', 'is_active', 'date_joined',
            'is_journalist', 'is_author', 'is_editor'
        ]
        read_only_fields = ['id', 'date_joined', 'is_verified']
    
    def get_is_journalist(self, obj):
        # Handle AnonymousUser
        if hasattr(obj, 'is_journalist') and callable(obj.is_journalist):
            return obj.is_journalist()
        return False
    
    def get_is_author(self, obj):
        # Handle AnonymousUser
        if hasattr(obj, 'is_author') and callable(obj.is_author):
            return obj.is_author()
        return False
    
    def get_is_editor(self, obj):
        # Handle AnonymousUser
        if hasattr(obj, 'is_editor') and callable(obj.is_editor):
            return obj.is_editor()
        return False


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration."""
    
    password = serializers.CharField(write_only=True, min_length=8)
    password2 = serializers.CharField(write_only=True, min_length=8)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password2', 'first_name', 'last_name']
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Passwords must match."})
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(**validated_data)
        return user


class CategorySerializer(serializers.ModelSerializer):
    """Serializer for Category model."""
    
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug']
        read_only_fields = ['id', 'slug']


class CommentSerializer(serializers.ModelSerializer):
    """Serializer for Comment model."""
    
    author = UserSerializer(source='user', read_only=True)
    
    class Meta:
        model = Comment
        fields = ['id', 'article', 'author', 'content', 'created_at']
        read_only_fields = ['id', 'author', 'created_at']


class ArticleSerializer(serializers.ModelSerializer):
    """Serializer for Article model."""
    
    author = UserSerializer(read_only=True)
    categories = CategorySerializer(many=True, read_only=True)
    comments = CommentSerializer(many=True, read_only=True)
    comments_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Article
        fields = [
            'id', 'title', 'slug', 'content', 'description', 'author',
            'categories', 'status', 'visibility', 'created_at', 'updated_at',
            'comments', 'comments_count'
        ]
        read_only_fields = ['id', 'slug', 'author', 'created_at', 'updated_at']
    
    def get_comments_count(self, obj):
        return obj.comments.count()


class ArticleListSerializer(serializers.ModelSerializer):
    """Simplified serializer for article listing."""
    
    author = UserSerializer(read_only=True)
    comments_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Article
        fields = [
            'id', 'title', 'slug', 'description', 'author',
            'status', 'created_at', 'comments_count'
        ]
        read_only_fields = ['id', 'slug', 'created_at']
    
    def get_comments_count(self, obj):
        return obj.comments.count()


class ArticleCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer for article creation and updates."""
    
    categories = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        many=True
    )
    
    class Meta:
        model = Article
        fields = ['title', 'content', 'description', 'categories', 'status', 'visibility']
    
    def create(self, validated_data):
        categories = validated_data.pop('categories', [])
        article = Article.objects.create(
            author=self.context['request'].user,
            **validated_data
        )
        article.categories.set(categories)
        return article
    
    def update(self, instance, validated_data):
        categories = validated_data.pop('categories', None)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        if categories is not None:
            instance.categories.set(categories)
        
        instance.save()
        return instance
