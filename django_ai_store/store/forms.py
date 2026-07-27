from django import forms
from .models import Product

class ProductForm(forms.ModelForm):
    description = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'rows': 4,
            'placeholder': 'Optional: AI will generate if left empty'
        })
    )

    price = forms.DecimalField(
        required=False,
        widget=forms.NumberInput(attrs={
            'placeholder': 'Optional: AI will predict if left empty'
        })
    )

    class Meta:
        model = Product
        fields = ['name', 'category', 'description', 'price']