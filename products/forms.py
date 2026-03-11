from django import forms
from django.forms import inlineformset_factory
from .models import Product, ProductImage, Category


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'category', 'description', 'price', 'compare_at_price',
                  'stock', 'is_active', 'is_featured']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].queryset = Category.objects.filter(is_active=True)


ProductImageFormSet = inlineformset_factory(
    Product, ProductImage,
    fields=['image', 'alt_text', 'is_primary'],
    extra=3,
    max_num=10,
    can_delete=True,
)
