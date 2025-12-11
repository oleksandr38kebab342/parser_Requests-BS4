from django.db import models


class Product(models.Model):
    product_code = models.CharField(max_length=64, unique=True)
    full_name = models.CharField(max_length=512)
    color = models.CharField(max_length=128, blank=True)
    memory = models.CharField(max_length=64, blank=True)
    manufacturer = models.CharField(max_length=128, blank=True)
    price_regular = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    price_sale = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    review_count = models.PositiveIntegerField(default=0)
    screen_diagonal = models.CharField(max_length=64, blank=True)
    screen_resolution = models.CharField(max_length=64, blank=True)
    characteristics = models.JSONField(default=dict, blank=True)
    images = models.JSONField(default=list, blank=True)
    source_url = models.URLField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"{self.product_code}: {self.full_name}"
