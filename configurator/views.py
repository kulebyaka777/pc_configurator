from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import Product
from .services import CompatibilityChecker


@api_view(['POST'])
def check_compatibility(request):
    """Принимает {"components": [1, 2, 3]} — список ID продуктов"""
    component_ids = request.data.get('components', [])
    
    if not component_ids or not isinstance(component_ids, list):
        return Response(
            {'error': 'Нужен массив components'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    if len(component_ids) > 20:
        return Response(
            {'error': 'Максимум 20 компонентов'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    checker = CompatibilityChecker(component_ids)
    result = checker.check()
    
    return Response(result)


@api_view(['GET'])
def compatible_products(request, category_slug):
    """Возвращает товары категории, совместимые с переданными компонентами"""
    component_ids_str = request.query_params.get('with_components', '')
    component_ids = [int(x) for x in component_ids_str.split(',') if x.strip().isdigit()]
    
    products = Product.objects.filter(
        category__slug=category_slug,
        is_available=True
    )
    
    if component_ids:
        try:
            checker = CompatibilityChecker(component_ids)
            existing = checker.products
            
            for ep in existing.filter(category__slug='cpu'):
                cpu_socket = ep.specs.get('socket')
                cpu_memory = ep.specs.get('memory_type')
                
                if category_slug == 'motherboard':
                    products = products.filter(
                        specs__socket=cpu_socket,
                        specs__memory_type=cpu_memory
                    )
        except Exception:
            pass
    
    from .serializers import ProductListSerializer
    serializer = ProductListSerializer(products, many=True)
    return Response(serializer.data)
# Create your views here.
