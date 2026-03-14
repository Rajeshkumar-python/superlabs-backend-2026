from django.shortcuts import render, redirect
from django.http import JsonResponse
import json


def index(request):
    """Landing page — redirects to product search."""
    return redirect('/shop/')


def shop(request):
    """Minimal product search/listing frontend."""
    return render(request, 'frontend/shop.html')


def product_detail(request, product_id):
    """Product detail frontend page."""
    return render(request, 'frontend/product_detail.html', {'product_id': product_id})


def admin_panel(request):
    """Simple admin panel for CRUD operations."""
    return render(request, 'frontend/admin_panel.html')
