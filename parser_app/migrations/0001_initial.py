from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Product",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("product_code", models.CharField(max_length=64, unique=True)),
                ("full_name", models.CharField(max_length=512)),
                ("color", models.CharField(blank=True, max_length=128)),
                ("memory", models.CharField(blank=True, max_length=64)),
                ("manufacturer", models.CharField(blank=True, max_length=128)),
                ("price_regular", models.DecimalField(blank=True, decimal_places=2, max_digits=12, null=True)),
                ("price_sale", models.DecimalField(blank=True, decimal_places=2, max_digits=12, null=True)),
                ("review_count", models.PositiveIntegerField(default=0)),
                ("screen_diagonal", models.CharField(blank=True, max_length=64)),
                ("screen_resolution", models.CharField(blank=True, max_length=64)),
                ("characteristics", models.JSONField(blank=True, default=dict)),
                ("images", models.JSONField(blank=True, default=list)),
                ("source_url", models.URLField()),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
        ),
    ]
