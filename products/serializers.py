from rest_framework import serializers
from .models import Product, ProductImage, Category


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description']


class ProductImageSerializer(serializers.ModelSerializer):
    url = serializers.ReadOnlyField()

    class Meta:
        model = ProductImage
        fields = ['id', 'url', 'image_url', 'alt_text', 'is_primary', 'order']


class ProductListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for listing / search results."""
    category = CategorySerializer(read_only=True)
    primary_image = serializers.SerializerMethodField()
    discount_percentage = serializers.ReadOnlyField()
    is_available = serializers.ReadOnlyField()

    class Meta:
        model = Product
        fields = [
            'id', 'sku', 'name', 'slug', 'short_description',
            'price', 'compare_at_price', 'discount_percentage',
            'category', 'availability', 'is_available',
            'featured', 'primary_image', 'created_at',
        ]

    def get_primary_image(self, obj):
        primary = obj.images.filter(is_primary=True).first() or obj.images.first()
        if primary:
            return ProductImageSerializer(primary).data
        return None


class ProductDetailSerializer(serializers.ModelSerializer):
    """Full serializer for product detail view."""
    category = CategorySerializer(read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    discount_percentage = serializers.ReadOnlyField()
    is_available = serializers.ReadOnlyField()

    class Meta:
        model = Product
        fields = [
            'id', 'sku', 'name', 'slug',
            'description', 'short_description',
            'price', 'compare_at_price', 'discount_percentage',
            'category', 'tags',
            'availability', 'is_available', 'stock_quantity',
            'featured', 'is_active',
            'images',
            'created_at', 'updated_at',
        ]


class ProductWriteSerializer(serializers.ModelSerializer):
    """Serializer for creating / updating products (admin)."""
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        source='category',
        required=False,
        allow_null=True,
    )
    images_data = serializers.ListField(
        child=serializers.DictField(), write_only=True, required=False
    )

    class Meta:
        model = Product
        fields = [
            'sku', 'name', 'slug',
            'description', 'short_description',
            'price', 'compare_at_price',
            'category_id', 'tags',
            'availability', 'stock_quantity',
            'featured', 'is_active',
            'images_data',
        ]

    def validate_sku(self, value):
        instance = self.instance
        if Product.objects.filter(sku=value).exclude(
            pk=instance.pk if instance else None
        ).exists():
            raise serializers.ValidationError("A product with this SKU already exists.")
        return value

    def create(self, validated_data):
        images_data = validated_data.pop('images_data', [])
        product = Product.objects.create(**validated_data)
        self._handle_images(product, images_data)
        return product

    def update(self, instance, validated_data):
        images_data = validated_data.pop('images_data', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if images_data is not None:
            instance.images.all().delete()
            self._handle_images(instance, images_data)
        return instance

    def _handle_images(self, product, images_data):
        for idx, img in enumerate(images_data):
            ProductImage.objects.create(
                product=product,
                image_url=img.get('image_url', ''),
                alt_text=img.get('alt_text', ''),
                is_primary=img.get('is_primary', idx == 0),
                order=img.get('order', idx),
            )
