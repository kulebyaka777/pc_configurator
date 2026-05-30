from django.urls import path
from . import views

urlpatterns = [
    path('check-compatibility/', views.check_compatibility, name='check-compatibility'),
    path('products/<slug:category_slug>/', views.compatible_products, name='compatible-products'),
]