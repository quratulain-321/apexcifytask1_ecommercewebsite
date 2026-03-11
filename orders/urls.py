from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('checkout/', views.checkout, name='checkout'),
    path('confirmation/<str:order_number>/', views.order_confirmation, name='order_confirmation'),
    path('my-orders/', views.order_list, name='order_list'),
    path('my-orders/<str:order_number>/', views.order_detail, name='order_detail'),
    path('track/<str:order_number>/', views.order_tracking, name='order_tracking'),
    path('vendor/orders/', views.vendor_order_list, name='vendor_order_list'),
    path('vendor/orders/<str:order_number>/update-status/', views.vendor_order_status_update, name='vendor_order_status_update'),
]
