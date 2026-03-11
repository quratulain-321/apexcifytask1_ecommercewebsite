from django.urls import path
from . import views

app_name = 'products'

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),
    path('products/', views.ProductListView.as_view(), name='product_list'),
    path('products/search/', views.ProductSearchView.as_view(), name='product_search'),
    path('products/category/<slug:slug>/', views.CategoryProductListView.as_view(), name='category_products'),
    path('products/<slug:slug>/', views.ProductDetailView.as_view(), name='product_detail'),
    path('vendor/products/', views.VendorProductListView.as_view(), name='vendor_product_list'),
    path('vendor/products/create/', views.ProductCreateView.as_view(), name='product_create'),
    path('vendor/products/<slug:slug>/edit/', views.ProductUpdateView.as_view(), name='product_update'),
    path('vendor/products/<slug:slug>/delete/', views.ProductDeleteView.as_view(), name='product_delete'),
]
