# SuperLabs – Backend Developer Task 2026

eCommerce Product Listing API built with **Django + Django REST Framework + PostgreSQL**.

---

## 🚀 Quick Start

### Option A — Docker (Recommended, zero setup)

```bash
# 1. Clone / unzip the project
cd superlabs_backend

# 2. Start everything (PostgreSQL + Django + seed data)
docker-compose up --build

# 3. Open in browser
#   Shop:       http://localhost:8000/shop/
#   Admin UI:   http://localhost:8000/admin-panel/
#   API Docs:   http://localhost:8000/api/docs/
#   Django Admin: http://localhost:8000/admin/
```

---

### Option B — Local (virtualenv)

```bash
# 1. Create and activate virtual environment
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env — set your PostgreSQL credentials

# 4. Create PostgreSQL database
psql -U postgres -c "CREATE DATABASE superlabs_db;"

# 5. Apply migrations
python manage.py migrate

# 6. Create Django superuser (for /admin/)
python manage.py createsuperuser

# 7. Seed sample products
python manage.py seed_products

# 8. Run development server
python manage.py runserver
```

Then visit:
- **Shop:** http://127.0.0.1:8000/shop/
- **Admin Panel:** http://127.0.0.1:8000/admin-panel/
- **API Docs (Swagger):** http://127.0.0.1:8000/api/docs/
- **Django Admin:** http://127.0.0.1:8000/admin/

---

## 📁 Project Structure

```
superlabs_backend/
├── manage.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
│
├── superlabs/               # Django project config
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── products/                # Main app
│   ├── models.py            # Product, ProductImage, Category
│   ├── serializers.py       # DRF serializers
│   ├── views.py             # API views
│   ├── urls.py              # API routes
│   ├── frontend_views.py    # Minimal frontend views
│   ├── frontend_urls.py     # Frontend routes
│   ├── pagination.py        # Custom paginator
│   ├── admin.py             # Django admin config
│   └── management/
│       └── commands/
│           └── seed_products.py
│
└── templates/
    └── frontend/
        ├── shop.html         # Product search/listing UI
        ├── product_detail.html
        └── admin_panel.html
```

---

## 🔌 API Reference

All APIs are documented at `/api/docs/` (Swagger UI) and `/api/redoc/`.

### Public Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/products/` | Search & list products with pagination |
| GET | `/api/products/?q=keyword&page=1` | Keyword search |
| GET | `/api/products/{uuid}/` | Product detail by ID |
| GET | `/api/products/search/{word}/` | Product detail by slug/SKU/name |
| GET | `/api/categories/` | List all categories |
| POST | `/api/categories/` | Create category |

### Admin Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/admin/products/` | List all products (including inactive) |
| POST | `/api/admin/products/` | Create product |
| GET | `/api/admin/products/{id}/` | Get product |
| PUT | `/api/admin/products/{id}/` | Full update |
| PATCH | `/api/admin/products/{id}/` | Partial update |
| DELETE | `/api/admin/products/{id}/` | Delete product |

### Query Parameters for Search

| Param | Description | Example |
|-------|-------------|---------|
| `q` | Keyword search | `?q=iphone` |
| `page` | Page number | `?page=2` |
| `page_size` | Results per page (max 100) | `?page_size=20` |
| `availability` | Filter by stock status | `?availability=in_stock` |
| `category` | Filter by category slug | `?category=smartphones` |
| `featured` | Featured only | `?featured=true` |
| `ordering` | Sort results | `?ordering=-price` |

### Sample API Response — Product List

```json
{
  "count": 6,
  "total_pages": 1,
  "current_page": 1,
  "page_size": 10,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
      "sku": "APL-IP15PRO-256",
      "name": "Apple iPhone 15 Pro",
      "slug": "apple-iphone-15-pro",
      "short_description": "Latest iPhone with titanium design.",
      "price": "134900.00",
      "compare_at_price": "149900.00",
      "discount_percentage": 10.0,
      "category": { "id": 1, "name": "Smartphones", "slug": "smartphones" },
      "availability": "in_stock",
      "is_available": true,
      "featured": true,
      "primary_image": {
        "id": 1,
        "url": "https://...",
        "alt_text": "iPhone 15 Pro",
        "is_primary": true
      }
    }
  ]
}
```

### Create Product — POST `/api/admin/products/`

```json
{
  "name": "Samsung Galaxy Tab S9",
  "sku": "SAM-TABS9-256",
  "short_description": "Premium Android tablet.",
  "description": "Full description here...",
  "price": "74999.00",
  "compare_at_price": "84999.00",
  "availability": "in_stock",
  "stock_quantity": 30,
  "category_id": 1,
  "tags": "samsung,tablet,android",
  "featured": false,
  "is_active": true,
  "images_data": [
    {
      "image_url": "https://example.com/tab-s9.jpg",
      "alt_text": "Samsung Galaxy Tab S9",
      "is_primary": true
    }
  ]
}
```

---

## 🗄️ Data Model

### Product
| Field | Type | Notes |
|-------|------|-------|
| id | UUID | Primary key, auto-generated |
| sku | CharField | Unique, required |
| name | CharField | Indexed for search |
| slug | SlugField | Unique, auto-generated from name |
| description | TextField | Full description |
| short_description | CharField | Max 500 chars |
| price | DecimalField | Required |
| compare_at_price | DecimalField | Original/crossed-out price |
| category | FK → Category | Nullable |
| tags | CharField | Comma-separated |
| availability | CharField | in_stock / out_of_stock / pre_order / discontinued |
| stock_quantity | PositiveIntegerField | |
| is_active | BooleanField | Hides from public API if False |
| featured | BooleanField | Highlights in listing |

### ProductImage
| Field | Type | Notes |
|-------|------|-------|
| product | FK → Product | |
| image | ImageField | Uploaded file |
| image_url | URLField | External URL |
| alt_text | CharField | |
| is_primary | BooleanField | |
| order | SmallIntegerField | Display order |

---

## 🌐 Deployment

### Deploy to Railway (Free)

```bash
# 1. Install Railway CLI
npm install -g @railway/cli

# 2. Login & create project
railway login
railway init

# 3. Add PostgreSQL plugin in Railway dashboard

# 4. Set environment variables in Railway:
#    SECRET_KEY, DEBUG=False, ALLOWED_HOSTS=your-app.railway.app
#    DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT (from Railway PostgreSQL plugin)

# 5. Deploy
railway up
```

### Deploy to Render

1. Create a new **Web Service** pointing to your GitHub repo.
2. Set **Build Command:** `pip install -r requirements.txt`
3. Set **Start Command:** `gunicorn superlabs.wsgi:application`
4. Add a **PostgreSQL** database from Render dashboard.
5. Set all env variables from `.env.example`.

---

## 🛠️ Tech Stack

- **Backend:** Django 4.2, Django REST Framework 3.15
- **Database:** PostgreSQL (via psycopg2)
- **API Docs:** drf-yasg (Swagger / OpenAPI)
- **CORS:** django-cors-headers
- **Container:** Docker + Docker Compose
- **Server:** Gunicorn
- **Config:** python-decouple (.env)

---

## 📊 Evaluation Checklist

| Criterion | Status |
|-----------|--------|
| Product data model | ✅ UUID PK, SKU, images, category, tags |
| REST API architecture | ✅ DRF ViewSets + GenericAPIViews |
| PostgreSQL integration | ✅ psycopg2, via settings |
| Swagger / OpenAPI docs | ✅ `/api/docs/` |
| Product Search API with pagination | ✅ `GET /api/products/?q=&page=` |
| Product Detail API | ✅ `GET /api/products/{id}/` and `/search/{word}/` |
| Admin CRUD | ✅ Full Create / Read / Update / Delete |
| Minimal frontend | ✅ Shop, Detail, Admin Panel |
| Docker deployment | ✅ Dockerfile + docker-compose |
| Seed data | ✅ `python manage.py seed_products` |
#   s u p e r l a b s - b a c k e n d - 2 0 2 6  
 