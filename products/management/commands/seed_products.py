"""
Management command to seed sample product data.
Run: python manage.py seed_products
"""
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from products.models import Product, ProductImage, Category
import uuid


SAMPLE_PRODUCTS = [
    {
        "name": "Apple iPhone 15 Pro",
        "short_description": "Latest iPhone with titanium design and A17 Pro chip.",
        "description": "The Apple iPhone 15 Pro features a titanium design, A17 Pro chip, 48MP main camera with 5x optical zoom, USB-C connectivity, and Action button. Available in natural titanium, blue titanium, white titanium, and black titanium.",
        "price": "134900.00",
        "compare_at_price": "149900.00",
        "sku": "APL-IP15PRO-256",
        "availability": "in_stock",
        "stock_quantity": 50,
        "featured": True,
        "tags": "apple,iphone,smartphone,5g",
        "category": "Smartphones",
        "images": [
            {"image_url": "https://store.storeimages.cdn-apple.com/4668/as-images.apple.com/is/iphone-15-pro-finish-select-202309-6-1inch-naturaltitanium?wid=5120&hei=2880&fmt=p-jpg&qlt=80&.v=1692845702708", "alt_text": "iPhone 15 Pro Natural Titanium", "is_primary": True},
        ],
    },
    {
        "name": "Samsung Galaxy S24 Ultra",
        "short_description": "Flagship Samsung phone with built-in S-Pen.",
        "description": "Samsung Galaxy S24 Ultra with Snapdragon 8 Gen 3, 200MP camera, built-in S Pen, 5000mAh battery, and 6.8-inch Dynamic AMOLED 2X display.",
        "price": "129999.00",
        "compare_at_price": "144999.00",
        "sku": "SAM-S24U-256",
        "availability": "in_stock",
        "stock_quantity": 35,
        "featured": True,
        "tags": "samsung,galaxy,android,smartphone",
        "category": "Smartphones",
        "images": [
            {"image_url": "https://images.samsung.com/is/image/samsung/p6pim/in/2401/gallery/in-galaxy-s24-ultra-s928-sm-s928bzkcins-thumb-539573052?$650_519_PNG$", "alt_text": "Samsung Galaxy S24 Ultra", "is_primary": True},
        ],
    },
    {
        "name": "Sony WH-1000XM5 Headphones",
        "short_description": "Industry-leading noise cancelling wireless headphones.",
        "description": "Sony WH-1000XM5 over-ear headphones with industry-leading noise cancellation, 30-hour battery life, multipoint connection, and Hi-Res Audio support.",
        "price": "29990.00",
        "compare_at_price": "34990.00",
        "sku": "SNY-WH1000XM5-BLK",
        "availability": "in_stock",
        "stock_quantity": 80,
        "featured": False,
        "tags": "sony,headphones,noise-cancelling,audio,wireless",
        "category": "Audio",
        "images": [
            {"image_url": "https://www.sony.co.in/image/5d02da5df552836db894cead8a68f5f3?fmt=png-alpha&wid=440", "alt_text": "Sony WH-1000XM5 Black", "is_primary": True},
        ],
    },
    {
        "name": "MacBook Air M3",
        "short_description": "Supercharged by M3 chip, fanless design.",
        "description": "MacBook Air with M3 chip, 15.3-inch Liquid Retina display, up to 18 hours battery life, 8GB RAM, 256GB SSD. Fanless and silent.",
        "price": "134900.00",
        "compare_at_price": None,
        "sku": "APL-MBA-M3-256",
        "availability": "in_stock",
        "stock_quantity": 25,
        "featured": True,
        "tags": "apple,macbook,laptop,m3,macos",
        "category": "Laptops",
        "images": [
            {"image_url": "https://store.storeimages.cdn-apple.com/4668/as-images.apple.com/is/macbook-air-midnight-select-20220606?wid=452&hei=420&fmt=jpeg&qlt=95&.v=1653084303665", "alt_text": "MacBook Air Midnight", "is_primary": True},
        ],
    },
    {
        "name": "Logitech MX Master 3S",
        "short_description": "Advanced wireless mouse for performance professionals.",
        "description": "Logitech MX Master 3S with 8000 DPI any-surface tracking, quiet clicks, USB-C charging, MagSpeed electromagnetic scroll wheel, and multi-device connectivity.",
        "price": "9995.00",
        "compare_at_price": "12995.00",
        "sku": "LOG-MXMASTER3S-GRY",
        "availability": "in_stock",
        "stock_quantity": 120,
        "featured": False,
        "tags": "logitech,mouse,wireless,productivity",
        "category": "Accessories",
        "images": [
            {"image_url": "https://resource.logitech.com/content/dam/gaming/en/products/mx-master-3s/mx-master-3s-top-view.png", "alt_text": "Logitech MX Master 3S", "is_primary": True},
        ],
    },
    {
        "name": "Dell XPS 15 (2024)",
        "short_description": "Premium 15-inch laptop with OLED display.",
        "description": "Dell XPS 15 with Intel Core Ultra 7 processor, 15.6-inch 3.5K OLED touch display, NVIDIA GeForce RTX 4060, 16GB DDR5 RAM, 512GB SSD.",
        "price": "179990.00",
        "compare_at_price": "199990.00",
        "sku": "DEL-XPS15-2024-512",
        "availability": "pre_order",
        "stock_quantity": 0,
        "featured": True,
        "tags": "dell,laptop,xps,oled,windows",
        "category": "Laptops",
        "images": [
            {"image_url": "https://i.dell.com/is/image/DellContent/content/dam/ss2/product-images/dell-client-products/notebooks/xps-notebooks/xps-15-9530/media-gallery/black/notebook-xps-15-9530-black-gallery-1.psd?fmt=pjpg&pscan=auto&scl=1&wid=4000&hei=3000&qlt=100,1&resMode=sharp2&size=4000,3000", "alt_text": "Dell XPS 15", "is_primary": True},
        ],
    },
]


class Command(BaseCommand):
    help = 'Seed sample products into the database'

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE("Seeding sample products..."))

        for item in SAMPLE_PRODUCTS:
            # Get or create category
            category_name = item.pop('category')
            category, _ = Category.objects.get_or_create(
                name=category_name,
                defaults={'slug': slugify(category_name)},
            )

            images_data = item.pop('images', [])

            # Build slug
            slug = slugify(item['name'])
            counter = 1
            base_slug = slug
            while Product.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1

            product, created = Product.objects.get_or_create(
                sku=item['sku'],
                defaults={
                    **item,
                    'slug': slug,
                    'category': category,
                },
            )

            if created:
                for idx, img in enumerate(images_data):
                    ProductImage.objects.create(
                        product=product,
                        image_url=img.get('image_url', ''),
                        alt_text=img.get('alt_text', ''),
                        is_primary=img.get('is_primary', idx == 0),
                        order=idx,
                    )
                self.stdout.write(self.style.SUCCESS(f"  ✓ Created: {product.name}"))
            else:
                self.stdout.write(self.style.WARNING(f"  – Skipped (exists): {product.name}"))

        self.stdout.write(self.style.SUCCESS("\n✅ Seeding complete!"))
