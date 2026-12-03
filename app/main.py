from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, HTTPException, Query, Response, status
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
    title="Catalog API",
    description="A REST API for managing a small product catalog.",
    version="1.0.0",
    lifespan=lifespan,
)

@app.get("/", response_class=HTMLResponse, tags=["Health"])
def home():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <meta name="google-site-verification" content="o5keJWvawr83LOFpbASlh1wcTGmwT0NyN0k_joowlSY" />
        <meta http-equiv="refresh" content="0; url=/docs">
        <title>Catalog API</title>
    </head>
    <body>
        <p>Redirecting to API documentation...</p>
        <a href="/docs">Open API Documentation</a>
    </body>
    </html>
    """


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok", "service": "Catalog API"}


@app.post(
    "/products",
    response_model=ProductRead,
    status_code=status.HTTP_201_CREATED,
    tags=["Products"],
)
def create_product(payload: ProductCreate, db: Session = Depends(get_db)):
    product = Product(**payload.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@app.get("/products", response_model=list[ProductRead], tags=["Products"])
def list_products(
    search: str | None = Query(default=None, min_length=1, max_length=120),
    category: str | None = Query(default=None, min_length=1, max_length=80),
    db: Session = Depends(get_db),
):
    statement = select(Product).order_by(Product.id.desc())
    if search:
        statement = statement.where(Product.name.ilike(f"%{search}%"))
    if category:
        statement = statement.where(Product.category.ilike(category))
    return list(db.scalars(statement).all())


@app.get("/products/{product_id}", response_model=ProductRead, tags=["Products"])
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.patch("/products/{product_id}", response_model=ProductRead, tags=["Products"])
def update_product(
    product_id: int,
    payload: ProductUpdate,
    db: Session = Depends(get_db),
):
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(product, field, value)

    db.commit()
    db.refresh(product)
    return product


@app.delete(
    "/products/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Products"],
)
def delete_product(product_id: int, db: Session = Depends(get_db)):
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    db.delete(product)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
