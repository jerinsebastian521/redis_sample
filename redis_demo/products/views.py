from rest_framework.response import Response
from rest_framework.decorators import api_view
from django.core.cache import cache
from .models import Product

@api_view(['GET'])
def get_product(request, product_id):

    cache_key = f"product:{product_id}"

    # 1️⃣ Check Redis first
    cached_data = cache.get(cache_key)
    if cached_data:
        return Response({
            "source": "redis",
            "data": cached_data
        })

    # 2️⃣ If not found in Redis → fetch from DB
    try:
        product = Product.objects.get(id=product_id)
    except Product.DoesNotExist:
        return Response({"error": "Not found"}, status=404)

    data = {
        "id": product.id,
        "name": product.name,
        "price": str(product.price)
    }

    # 3️⃣ Store in Redis for 60 seconds
    cache.set(cache_key, data, timeout=60)

    return Response({
        "source": "database",
        "data": data
    })