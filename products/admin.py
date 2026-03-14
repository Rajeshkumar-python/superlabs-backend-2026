from django.contrib import admin
from django.utils.html import format_html
from .models import Product, ProductImage, Category


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ['image', 'image_url', 'alt_text', 'is_primary', 'order']


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ['name']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'sku', 'price', 'availability',
        'stock_quantity', 'featured', 'is_active', 'created_at',
    ]
    list_filter = ['availability', 'is_active', 'featured', 'category']
    search_fields = ['name', 'sku', 'description', 'tags']
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ['id', 'created_at', 'updated_at']
    list_editable = ['is_active', 'featured', 'availability']
    inlines = [ProductImageInline]
    fieldsets = (
        ('Identity', {
            'fields': ('id', 'sku', 'name', 'slug'),
        }),
        ('Content', {
            'fields': ('short_description', 'description'),
        }),
        ('Pricing', {
            'fields': ('price', 'compare_at_price'),
        }),
        ('Classification', {
            'fields': ('category', 'tags'),
        }),
        ('Inventory', {
            'fields': ('availability', 'stock_quantity'),
        }),
        ('Visibility', {
            'fields': ('is_active', 'featured'),
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ['product', 'is_primary', 'order', 'image_preview']
    list_filter = ['is_primary']

    def image_preview(self, obj):
        url = obj.url
        if url:
            return format_html('<img src="{}" style="height:50px;"/>', url)
        return '-'
    image_preview.short_description = 'Preview'
