from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Category, Product, CompatibilityRule, Build


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'order']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['manufacturer', 'model', 'category', 'price', 'is_available']
    list_filter = ['category', 'is_available']
    search_fields = ['manufacturer', 'model']


@admin.register(CompatibilityRule)
class CompatibilityRuleAdmin(admin.ModelAdmin):
    list_display = ['source_category', 'target_category', 'rule_type', 'source_spec_path', 'target_spec_path']


@admin.register(Build)
class BuildAdmin(admin.ModelAdmin):
    list_display = ['name', 'total_price', 'is_public', 'created_at']