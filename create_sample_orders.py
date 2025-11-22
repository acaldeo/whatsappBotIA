#!/usr/bin/env python3
# create_sample_orders.py - Script para crear pedidos de ejemplo en la base de datos
# Este script se usa para poblar la base de datos con datos de prueba
# Crea 2 pedidos de ejemplo para testing y desarrollo

from app.database import SessionLocal
from app import crud, schemas

# Crear sesión de base de datos
db = SessionLocal()

# Obtener empresa de prueba
company = crud.get_company_by_api_key(db, "test_api_key")
if not company:
    print("Company not found")
    exit(1)

# Obtener cliente de prueba
customer = crud.get_customer_by_phone(db, company_id=company.id, phone_number="5491122334455")
if not customer:
    print("Customer not found")
    exit(1)

# Obtener producto de prueba
product = crud.get_product_by_name(db, company_id=company.id, name="Pizza Napolitana")
if not product:
    print("Product not found")
    exit(1)

# Crear pedidos de ejemplo
for i in range(1, 3):
    order = crud.create_order(db, schemas.OrderCreate(
        company_id=company.id,
        customer_id=customer.id,
        items=[schemas.OrderItemCreateInOrder(
            product_id=product.id,
            quantity=i,
            unit_price=1500.0
        )]
    ), company.id)
    print(f"Created order {order.id}")

print("Sample orders created")