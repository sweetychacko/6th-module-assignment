from django.urls import path
from .views import add_product, product_list,delete_product

urlpatterns = [
    path('', product_list, name='product_list'),        
    path('add/', add_product, name='add_product'),  
    path('delete/<int:pk>/', delete_product, name='delete_product'),    
]