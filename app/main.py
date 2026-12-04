
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Path, Query, Response, status
from fastapi.responses import HTMLResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from .models import Product
from .schemas import ProductCreate, ProductRead, ProductUpdate


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Catalog API | رابط مدیریت محصولات",
    description="""
    ## معرفی | Introduction

    یک API برای مدیریت فهرست محصولات و موجودی فروشگاه.

    A REST API for managing a store's product catalog and inventory.

    ## امکانات | Features

    - ایجاد محصول | Create products
    - مشاهده محصولات | View products
    - جستجوی محصولات | Search products
    - ویرایش محصول | Update products
    - حذف محصول | Delete products
    """,
    version="1.0.0",
    lifespan=lifespan,
    openapi_tags=[
        {
            "name": "Health | سلامت",
            "description": "بررسی وضعیت سرویس | Check service status",
        },
        {
            "name": "Products | محصولات",
            "description": "مدیریت محصولات | Manage products",
        },
    ],
)


@app.get("/", response_class=HTMLResponse, tags=["Health | سلامت"])
def home():
    return """
    <!DOCTYPE html>
    <html lang="fa">
    <head>
        <meta charset="UTF-8">
        <meta name="google-site-verification" content="o5keJWvawr83LOFpbASlh1wcTGmwT0NyN0k_joowlSY" />
        <title>Catalog API | رابط مدیریت محصولات</title>
    </head>
    <body>
        <h1>Catalog API | رابط مدیریت محصولات</h1>
        <p>یک API برای مدیریت فهرست محصولات و موجودی فروشگاه.</p>
        <p>A REST API for managing a product catalog and inventory.</p>
        <p><a href="/docs">مشاهده مستندات API | Open API Documentation</a></p>
    </body>
    </html>
    """


@app.get(
    "/health",
    tags=["Health | سلامت"],
    summary="بررسی سلامت سرویس | Health Check",
    description="بررسی فعال بودن API | Check whether the API is running.",
)
def health_check():
    return {
        "status": "ok",
        "service": "Catalog API",
        "message": "سرویس فعال است | Service is running",
    }


@app.post(
    "/products",
    response_model=ProductRead,
    status_code=status.HTTP_201_CREATED,
    tags=["Products | محصولات"],
    summary="ایجاد محصول | Create Product",
    description="ثبت یک محصول جدید در فهرست محصولات | Add a new product to the catalog.",
)
def create_product(payload: ProductCreate, db: Session = Depends(get_db)):
    product = Product(**payload.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@app.get(
    "/products",
    response_model=list[ProductRead],
    tags=["Products | محصولات"],
    summary="مشاهده محصولات | List Products",
    description="دریافت فهرست محصولات با امکان جستجو و فیلتر دسته‌بندی | Get products with optional search and category filters.",
)
def list_products(
    search: str | None = Query(
        default=None,
        min_length=1,
        max_length=120,
        description="جستجو بر اساس نام محصول | Search by product name",
    ),
    category: str | None = Query(
        default=None,
        min_length=1,
        max_length=80,
        description="فیلتر بر اساس دسته‌بندی | Filter by category",
    ),
    db: Session = Depends(get_db),
):
    statement = select(Product).order_by(Product.id.desc())

    if search:
        statement = statement.where(Product.name.ilike(f"%{search}%"))

    if category:
        statement = statement.where(Product.category.ilike(category))

    return list(db.scalars(statement).all())


@app.get(
    "/products/{product_id}",
    response_model=ProductRead,
    tags=["Products | محصولات"],
    summary="مشاهده یک محصول | Get Product",
    description="دریافت اطلاعات یک محصول با شناسه آن | Get a product by its ID.",
)
def get_product(
    product_id: int = Path(
        description="شناسه محصول | Product ID"
    ),
    db: Session = Depends(get_db),
):
    product = db.get(Product, product_id)

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="محصول پیدا نشد | Product not found",
        )

    return product


@app.patch(
    "/products/{product_id}",
    response_model=ProductRead,
    tags=["Products | محصولات"],
    summary="ویرایش محصول | Update Product",
    description="ویرایش بخشی از اطلاعات محصول | Update selected product fields.",
)
def update_product(
    payload: ProductUpdate,
    product_id: int = Path(
        description="شناسه محصول | Product ID"
    ),
    db: Session = Depends(get_db),
):
    product = db.get(Product, product_id)

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="محصول پیدا نشد | Product not found",
        )

    updates = payload.model_dump(exclude_unset=True)

    for field, value in updates.items():
        setattr(product, field, value)

    db.commit()
    db.refresh(product)
    return product


@app.delete(
    "/products/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Products | محصولات"],
    summary="حذف محصول | Delete Product",
    description="حذف یک محصول از فهرست | Delete a product from the catalog.",
)
def delete_product(
    product_id: int = Path(
        description="شناسه محصول | Product ID"
    ),
    db: Session = Depends(get_db),
):
    product = db.get(Product, product_id)

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="محصول پیدا نشد | Product not found",
        )

    db.delete(product)
    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)
