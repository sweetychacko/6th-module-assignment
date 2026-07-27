from django.db import models

class Product(models.Model):
    CATEGORY_CHOICES = [
        ('electronics', 'Electronics'),
        ('clothing', 'Clothing & Apparel'),
        ('home', 'Home & Kitchen'),
        ('books', 'Books'),
        ('other', 'Other'),
    ]

    name = models.CharField(max_length=200)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    description = models.TextField(blank=True, help_text="AI will generate automatically if left empty")
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, help_text="AI will predict price if left empty")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name