from django.db.models import Q
from rest_framework import generics, status, filters
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import Product, Category
from .serializers import (
    ProductListSerializer,
    ProductDetailSerializer,
    ProductWriteSerializer,
    CategorySerializer,
)
from .pagination import ProductPagination


# ──────────────────────────────────────────────
# Swagger parameter definitions
# ──────────────────────────────────────────────
search_param = openapi.Parameter(
    'q', openapi.IN_QUERY,
    description="Search keyword — matches product name, description, SKU or tags",
    type=openapi.TYPE_STRING,
    required=False,
)
page_param = openapi.Parameter(
    'page', openapi.IN_QUERY,
    description="Page number (default: 1)",
    type=openapi.TYPE_INTEGER,
    required=False,
)
page_size_param = openapi.Parameter(
    'page_size', openapi.IN_QUERY,
    description="Results per page (default: 10, max: 100)",
    type=openapi.TYPE_INTEGER,
    required=False,
)
availability_param = openapi.Parameter(
    'availability', openapi.IN_QUERY,
    description="Filter by availability: in_stock | out_of_stock | pre_order | discontinued",
    type=openapi.TYPE_STRING,
    required=False,
)
category_param = openapi.Parameter(
    'category', openapi.IN_QUERY,
    description="Filter by category slug",
    type=openapi.TYPE_STRING,
    required=False,
)
featured_param = openapi.Parameter(
    'featured', openapi.IN_QUERY,
    description="Filter featured products: true | false",
    type=openapi.TYPE_BOOLEAN,
    required=False,
)
ordering_param = openapi.Parameter(
    'ordering', openapi.IN_QUERY,
    description="Sort by field: price | -price | name | -name | created_at | -created_at",
    type=openapi.TYPE_STRING,
    required=False,
)


# ──────────────────────────────────────────────
# Product Search / List
# ──────────────────────────────────────────────
class ProductListView(generics.ListAPIView):
    """
    GET /api/products/?q=keyword&page=1

    Search and list products with full-text matching and pagination.
    Supports filtering by availability, category, and featured status.
    """
    serializer_class = ProductListSerializer
    pagination_class = ProductPagination

    @swagger_auto_schema(
        operation_summary="Search & list products",
        operation_description=(
            "Returns a paginated list of active products.\n\n"
            "Use the `q` parameter for keyword search across name, description, SKU, and tags.\n"
            "Combine with filters like `availability`, `category`, and `featured` for refined results."
        ),
        manual_parameters=[
            search_param, page_param, page_size_param,
            availability_param, category_param,
            featured_param, ordering_param,
        ],
        tags=['Products'],
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def get_queryset(self):
        queryset = Product.objects.filter(is_active=True).prefetch_related('images').select_related('category')

        # Keyword search
        q = self.request.query_params.get('q', '').strip()
        if q:
            queryset = queryset.filter(
                Q(name__icontains=q) |
                Q(description__icontains=q) |
                Q(short_description__icontains=q) |
                Q(sku__icontains=q) |
                Q(tags__icontains=q)
            )

        # Filter: availability
        availability = self.request.query_params.get('availability')
        if availability:
            queryset = queryset.filter(availability=availability)

        # Filter: category slug
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category__slug=category)

        # Filter: featured
        featured = self.request.query_params.get('featured')
        if featured is not None:
            queryset = queryset.filter(featured=featured.lower() == 'true')

        # Ordering
        ordering = self.request.query_params.get('ordering', '-created_at')
        allowed_ordering = ['price', '-price', 'name', '-name', 'created_at', '-created_at']
        if ordering in allowed_ordering:
            queryset = queryset.order_by(ordering)

        return queryset


# ──────────────────────────────────────────────
# Product Detail by ID (UUID)
# ──────────────────────────────────────────────
class ProductDetailView(generics.RetrieveAPIView):
    """
    GET /api/products/{id}/

    Retrieve full product details by UUID.
    """
    serializer_class = ProductDetailSerializer
    queryset = Product.objects.filter(is_active=True).prefetch_related('images').select_related('category')
    lookup_field = 'id'

    @swagger_auto_schema(
        operation_summary="Get product by ID",
        operation_description="Retrieve complete details of a product using its UUID.",
        tags=['Products'],
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


# ──────────────────────────────────────────────
# Product Detail by Search Word / Slug / SKU
# ──────────────────────────────────────────────
class ProductSearchDetailView(APIView):
    """
    GET /api/products/search/{search_word}/

    Retrieve product details by slug, SKU, or partial name match.
    Matches: slug → SKU → first name match.
    """

    @swagger_auto_schema(
        operation_summary="Get product by slug / SKU / name",
        operation_description=(
            "Fetches a product by matching against slug, SKU, or name (in that priority order).\n\n"
            "Example: `/api/products/search/iphone-15/` or `/api/products/search/SKU-001/`"
        ),
        tags=['Products'],
    )
    def get(self, request, search_word):
        product = (
            Product.objects.filter(slug=search_word, is_active=True).first() or
            Product.objects.filter(sku__iexact=search_word, is_active=True).first() or
            Product.objects.filter(name__icontains=search_word, is_active=True).first()
        )
        if not product:
            return Response(
                {'detail': f"No product found matching '{search_word}'."},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = ProductDetailSerializer(product, context={'request': request})
        return Response(serializer.data)


# ──────────────────────────────────────────────
# Admin: Product CRUD
# ──────────────────────────────────────────────
class AdminProductListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/admin/products/  — List all products (including inactive)
    POST /api/admin/products/  — Create a new product
    """
    queryset = Product.objects.all().prefetch_related('images').select_related('category')
    pagination_class = ProductPagination

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ProductWriteSerializer
        return ProductListSerializer

    @swagger_auto_schema(
        operation_summary="[Admin] List all products",
        operation_description="Returns all products including inactive ones. Intended for admin use.",
        manual_parameters=[page_param, page_size_param, search_param],
        tags=['Admin'],
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_summary="[Admin] Create product",
        operation_description=(
            "Create a new product. Include `images_data` array for product images.\n\n"
            "**Example images_data:**\n"
            "```json\n"
            "[{\"image_url\": \"https://example.com/img.jpg\", \"alt_text\": \"Front view\", \"is_primary\": true}]\n"
            "```"
        ),
        request_body=ProductWriteSerializer,
        tags=['Admin'],
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)

    def get_queryset(self):
        queryset = super().get_queryset()
        q = self.request.query_params.get('q', '').strip()
        if q:
            queryset = queryset.filter(
                Q(name__icontains=q) | Q(sku__icontains=q)
            )
        return queryset


class AdminProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /api/admin/products/{id}/  — Retrieve product
    PUT    /api/admin/products/{id}/  — Full update
    PATCH  /api/admin/products/{id}/  — Partial update
    DELETE /api/admin/products/{id}/  — Delete product
    """
    queryset = Product.objects.all()
    lookup_field = 'id'

    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return ProductWriteSerializer
        return ProductDetailSerializer

    @swagger_auto_schema(operation_summary="[Admin] Get product detail", tags=['Admin'])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @swagger_auto_schema(operation_summary="[Admin] Update product (full)", tags=['Admin'])
    def put(self, request, *args, **kwargs):
        return super().put(request, *args, **kwargs)

    @swagger_auto_schema(operation_summary="[Admin] Update product (partial)", tags=['Admin'])
    def patch(self, request, *args, **kwargs):
        return super().patch(request, *args, **kwargs)

    @swagger_auto_schema(operation_summary="[Admin] Delete product", tags=['Admin'])
    def delete(self, request, *args, **kwargs):
        return super().delete(request, *args, **kwargs)


# ──────────────────────────────────────────────
# Categories
# ──────────────────────────────────────────────
class CategoryListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/categories/  — List all categories
    POST /api/categories/  — Create a category (admin)
    """
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

    @swagger_auto_schema(operation_summary="List categories", tags=['Categories'])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @swagger_auto_schema(operation_summary="Create category", tags=['Categories'])
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)
