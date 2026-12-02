from django.core.cache import cache

from catalog.models import Product



def get_products_by_category(category_id):
    return Product.objects.filter(category_id=category_id)


def get_all_products():
    products = cache.get("all_products")

    if products is None:
        products = list(Product.objects.all())
        cache.set("all_products", products, 60 * 15)

    return products