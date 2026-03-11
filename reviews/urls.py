from django.urls import path
from . import views

app_name = 'reviews'

urlpatterns = [
    path('add/<int:product_id>/', views.review_add, name='review_add'),
    path('edit/<int:pk>/', views.review_edit, name='review_edit'),
    path('delete/<int:pk>/', views.review_delete, name='review_delete'),
]
