#!/usr/bin/env python3
# setup_sample_data.py - Script para configurar datos de ejemplo en la base de datos
# Este script crea una empresa de prueba, un cliente, productos y configura
# la base de datos con datos iniciales para testing y desarrollo

from app.database import SessionLocal
from app import crud, schemas

# Crear sesión de base de datos
db = SessionLocal()

# Verificar si la empresa ya existe
existing_company = crud.get_company_by_api_key(db, "test_api_key")
if existing_company:
    print(f"Company already exists: {existing_company.name} (ID: {existing_company.id})")
    company = existing_company
else:
    # Crear empresa de ejemplo con configuración de seña
    company = crud.create_company(db, schemas.CompanyCreate(
        name="Test Company",
        whatsapp_number="5491122334455",
        api_key="test_api_key",
        require_deposit=True,
        deposit_percentage=50.0
    ))
    print(f"Created company: {company.name} (ID: {company.id})")

# Verificar si el cliente ya existe
existing_customer = crud.get_customer_by_phone(db, company.id, "5491122334455")
if existing_customer:
    print(f"Customer already exists: {existing_customer.name} (ID: {existing_customer.id})")
    customer = existing_customer
else:
    # Crear cliente de ejemplo
    customer = crud.create_customer(db, schemas.CustomerCreate(
        name="Test Customer",
        phone_number="5491122334455"
    ), company_id=company.id)
    print(f"Created customer: {customer.name} (ID: {customer.id})")

# Crear productos de ejemplo
products = [
    {"name": "Pizza Napolitana", "price": 100.0, "stock": 10},
    {"name": "Pizza Margherita", "price": 50.0, "stock": 5}
]

for prod in products:
    product = crud.create_product(db, schemas.ProductCreate(**prod), company_id=company.id)
    if product:
        print(f"Created product: {product.name} (ID: {product.id}) - ${product.price}")
    else:
        print(f"Product {prod['name']} already exists")

print("Sample data created successfully!")
print(f"API Key: {company.api_key}")