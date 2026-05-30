from rest_framework import serializers
from .models import Product, Category, Build


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'order']


class ProductListSerializer(serializers.ModelSerializer):
    """Краткий сериализатор для списков."""
    category_slug = serializers.CharField(source='category.slug')

    class Meta:
        model = Product
        fields = [
            'id', 'category', 'category_slug',
            'manufacturer', 'model', 'price',
            'specs', 'image_url'
        ]


class BuildSerializer(serializers.ModelSerializer):
    class Meta:
        model = Build
        fields = '__all__'
        read_only_fields = ['created_at']