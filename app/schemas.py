
from pydantic import BaseModel, ConfigDict, Field


class ProductCreate(BaseModel):
    """ساخت محصول جدید | Create a new product."""

    name: str = Field(
        min_length=2,
        max_length=120,
        description="نام محصول | Product name"
    )
    category: str = Field(
        min_length=2,
        max_length=80,
        description="دسته‌بندی محصول | Product category"
    )
    price: float = Field(
        ge=0,
        description="قیمت محصول | Product price"
    )
    stock: int = Field(
        ge=0,
        default=0,
        description="تعداد موجودی محصول | Product stock quantity"
    )


class ProductUpdate(BaseModel):
    """ویرایش اطلاعات محصول | Update product information."""

    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=120,
        description="نام جدید محصول | New product name"
    )
    category: str | None = Field(
        default=None,
        min_length=2,
        max_length=80,
        description="دسته‌بندی جدید | New product category"
    )
    price: float | None = Field(
        default=None,
        ge=0,
        description="قیمت جدید | New product price"
    )
    stock: int | None = Field(
        default=None,
        ge=0,
        description="موجودی جدید | New stock quantity"
    )


class ProductRead(BaseModel):
    """نمایش اطلاعات محصول | Product information response."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="شناسه محصول | Product ID")
    name: str = Field(description="نام محصول | Product name")
    category: str = Field(description="دسته‌بندی | Category")
    price: float = Field(description="قیمت | Price")
    stock: int = Field(description="موجودی | Stock quantity")
