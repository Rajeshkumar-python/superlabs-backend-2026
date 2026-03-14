from django.urls import path
from .frontend_views import index, shop, product_detail, admin_panel

urlpatterns = [
    path('', index, name='index'),
    path('shop/', shop, name='shop'),
    path('shop/<str:product_id>/', product_detail, name='product-detail-page'),
    path('admin-panel/', admin_panel, name='admin-panel'),
]
