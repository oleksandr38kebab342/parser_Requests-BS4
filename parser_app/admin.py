from django.contrib import admin

from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("product_code", "full_name", "manufacturer", "price_regular", "price_sale")
    search_fields = ("product_code", "full_name", "manufacturer")
