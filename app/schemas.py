# schemas.py - Definición de esquemas Pydantic para validación de datos
# Estos esquemas se usan para validar los datos de entrada y salida de la API
# Cada esquema corresponde a un modelo de base de datos y define las reglas de validación

from pydantic import BaseModel, field_validator
from datetime import datetime
from typing import Optional, List

# Company schemas - Esquemas para la entidad Company
class CompanyBase(BaseModel):
    name: str
    whatsapp_number: Optional[str] = None
    api_key: Optional[str] = None
    require_deposit: Optional[bool] = False
    deposit_percentage: Optional[float] = 0.0
    deposit_alias: Optional[str] = None
    auto_reminders_enabled: Optional[bool] = False
    reminder_interval_days: Optional[int] = 2
    response_message: Optional[str] = None

class CompanyCreate(CompanyBase):
    pass

class CompanyUpdate(BaseModel):
    name: Optional[str] = None
    whatsapp_number: Optional[str] = None
    api_key: Optional[str] = None
    require_deposit: Optional[bool] = None
    deposit_percentage: Optional[float] = None
    auto_reminders_enabled: Optional[bool] = None
    reminder_interval_days: Optional[int] = None
    response_message: Optional[str] = None

class CompanyResponse(CompanyBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

class Company(CompanyBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

# Deposit config schemas
class CompanyDepositConfig(BaseModel):
    require_deposit: bool
    deposit_percentage: Optional[float] = None
    deposit_alias: Optional[str] = None

class CompanyDepositConfigResponse(BaseModel):
    company_id: int
    require_deposit: bool
    deposit_percentage: float
    deposit_alias: Optional[str] = None
    message: str

class CompanyReminderConfig(BaseModel):
    auto_reminders_enabled: bool
    reminder_interval_days: int

class CompanyReminderConfigResponse(BaseModel):
    company_id: int
    auto_reminders_enabled: bool
    reminder_interval_days: int
    message: str

# JWT Authentication schemas
class UserLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    user_id: Optional[int] = None
    username: Optional[str] = None

class CompanyResponseMessage(BaseModel):
    response_message: Optional[str] = None

class CompanyResponseMessageResponse(BaseModel):
    company_id: int
    response_message: Optional[str] = None
    message: str

# User schemas - Esquemas para la entidad User
class UserBase(BaseModel):
    username: str
    name: str
    email: str
    role: Optional[str] = "admin"

class UserCreate(UserBase):
    username: str
    password: str
    company_id: int

class User(UserBase):
    id: int
    company_id: int
    created_at: datetime

    class Config:
        from_attributes = True

# Product schemas
class ProductBase(BaseModel):
    name: str
    price: float
    stock: int
    is_available: bool = True

    @field_validator('price')
    @classmethod
    def validate_price(cls, v):
        if v <= 0:
            raise ValueError('Price must be greater than zero')
        return v

    @field_validator('stock')
    @classmethod
    def validate_stock(cls, v):
        if v < 0:
            raise ValueError('Stock must be non-negative')
        return v

class ProductCreate(ProductBase):
    pass  # company_id will be added in the endpoint from auth

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    price: Optional[float] = None
    stock: Optional[int] = None
    is_available: Optional[bool] = None

    @field_validator('price')
    @classmethod
    def validate_price(cls, v):
        if v is not None and v <= 0:
            raise ValueError('Price must be greater than zero')
        return v

    @field_validator('stock')
    @classmethod
    def validate_stock(cls, v):
        if v is not None and v < 0:
            raise ValueError('Stock must be non-negative')
        return v

class ProductResponse(BaseModel):
    id: int
    name: str
    price: float
    stock: int
    is_available: bool
    company_id: int
    created_at: datetime

    class Config:
        from_attributes = True

class Product(ProductBase):
    id: int
    company_id: int
    created_at: datetime

    class Config:
        from_attributes = True

# Customer schemas
class CustomerBase(BaseModel):
    name: str
    phone_number: str

    @field_validator('phone_number')
    @classmethod
    def validate_phone_number(cls, v):
        if not v.isdigit() or len(v) < 8:
            raise ValueError('Phone number must contain only digits and be at least 8 characters long')
        return v

class CustomerCreate(CustomerBase):
    pass

class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    last_message: Optional[str] = None

class Customer(CustomerBase):
    id: int
    company_id: int
    last_message: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

class CustomerResponse(BaseModel):
    id: int
    name: str
    phone_number: str
    last_message: Optional[str] = None
    company_id: int
    created_at: datetime

    class Config:
        from_attributes = True

# OrderItem schemas
class OrderItemCreateInOrder(BaseModel):
    product_id: int
    quantity: int
    unit_price: float

# Order schemas
class OrderBase(BaseModel):
    total: float
    status: Optional[str] = "pending"
    deposit_required: Optional[float] = 0.0
    deposit_percentage: Optional[float] = 0.0
    deposit_paid: Optional[bool] = False
    deposit_payment_date: Optional[datetime] = None
    deposit_payment_method: Optional[str] = None
    raw_message: Optional[str] = None
    structured: Optional[str] = None

class OrderCreate(BaseModel):
    company_id: int
    customer_id: int
    items: List[OrderItemCreateInOrder]
    total: float
    deposit_required: Optional[float] = 0.0
    deposit_paid: Optional[bool] = False
    raw_message: Optional[str] = None
    structured: Optional[str] = None

class OrderUpdate(BaseModel):
    status: Optional[str] = None
    deposit_required: Optional[float] = None
    deposit_percentage: Optional[float] = None
    deposit_paid: Optional[bool] = None
    deposit_payment_date: Optional[datetime] = None
    deposit_payment_method: Optional[str] = None

class DepositPayment(BaseModel):
    deposit_paid: bool
    deposit_payment_method: Optional[str] = None


class Order(OrderBase):
    id: int
    company_id: int
    customer_id: int
    created_at: datetime

    class Config:
        from_attributes = True

# OrderItem schemas
class OrderItemBase(BaseModel):
    quantity: int
    price: float

class OrderItemCreate(OrderItemBase):
    order_id: int
    product_id: int

class OrderItem(OrderItemBase):
    id: int
    order_id: int
    product_id: int

    class Config:
        from_attributes = True

# ChatMessage schemas
class ChatMessageBase(BaseModel):
    sender: str
    message: str

class ChatMessageCreate(ChatMessageBase):
    company_id: int
    customer_id: int

class ChatMessage(ChatMessageBase):
    id: int
    company_id: int
    customer_id: int
    timestamp: datetime

    class Config:
        from_attributes = True

# New schemas for order responses
class OrderItemDetail(BaseModel):
    product: str
    quantity: int
    price: float

    class Config:
        from_attributes = True

class CustomerSummary(BaseModel):
    id: int
    name: str
    phone_number: str

    class Config:
        from_attributes = True

class OrderListItem(BaseModel):
    id: int
    customer: str
    total: float
    status: str
    deposit_required: float
    deposit_percentage: float
    deposit_paid: bool
    deposit_payment_date: Optional[datetime] = None
    deposit_payment_method: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

class OrderDetail(BaseModel):
    id: int
    customer: CustomerSummary
    items: List[OrderItemDetail]
    total: float
    status: str
    deposit_required: float
    deposit_percentage: float
    deposit_paid: bool
    deposit_payment_date: Optional[datetime] = None
    deposit_payment_method: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

class OrderDepositStatus(BaseModel):
    order_id: int
    customer_name: str
    total: float
    deposit_required: float
    deposit_paid: bool
    created_at: datetime

    class Config:
        from_attributes = True

class ReminderLog(BaseModel):
    id: int
    order_id: int
    company_id: int
    customer_name: str
    message: str
    sent_at: datetime

    class Config:
        from_attributes = True

class ReminderLogCreate(BaseModel):
    order_id: int
    company_id: int
    customer_name: str
    message: str

class ReminderSendResponse(BaseModel):
    sent: int
    details: List[dict]