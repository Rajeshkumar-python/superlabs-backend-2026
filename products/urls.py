from django.urls import path
from . import views

urlpatterns = [
    # Public product endpoints
    path('products/', views.ProductListView.as_view(), name='product-list'),
    path('products/<uuid:id>/', views.ProductDetailView.as_view(), name='product-detail'),
    path('products/search/<str:search_word>/', views.ProductSearchDetailView.as_view(), name='product-search-detail'),

    # Categories
    path('categories/', views.CategoryListCreateView.as_view(), name='category-list-create'),

    # Admin CRUD endpoints
    path('admin/products/', views.AdminProductListCreateView.as_view(), name='admin-product-list-create'),
    path('admin/products/<uuid:id>/', views.AdminProductDetailView.as_view(), name='admin-product-detail'),
]
