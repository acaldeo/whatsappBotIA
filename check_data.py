#!/usr/bin/env python3
# check_data.py - Script para verificar y mostrar datos existentes en la base de datos
# Este script se usa para inspeccionar el estado actual de la base de datos
# y mostrar información sobre empresas, productos, clientes y pedidos

from app.database import SessionLocal
from app import crud, schemas

# Crear sesión de base de datos
db = SessionLocal()

# Ver empresas existentes
companies = crud.get_companies(db)
print('🏢 Empresas existentes:')
for company in companies:
    print(f'  - {company.name} (ID: {company.id}) - API Key: {company.api_key}')

# Ver productos existentes
if companies:
    products = crud.get_products(db, company_id=companies[0].id)
    print(f'\n🍕 Productos existentes: {len(products)}')
    for product in products:
        print(f'  - {product.name} (ID: {product.id}) - ${product.price}')

    # Ver clientes existentes
    customers = crud.get_customers(db, company_id=companies[0].id)
    print(f'\n👥 Clientes existentes: {len(customers)}')
    for customer in customers:
        print(f'  - {customer.name} (ID: {customer.id}) - {customer.phone_number}')

    # Ver pedidos existentes
    orders = crud.get_orders(db, company_id=companies[0].id)
    print(f'\n📦 Pedidos existentes: {len(orders)}')
    for order in orders:
        print(f'  - Pedido {order.id} - Cliente: {order.customer.name} - Total: ${order.total} - Status: {order.status}')

    print('\n🎯 Resumen de datos existentes:')
    print(f'🔑 API Key para usar: {companies[0].api_key}')
else:
    print('❌ No hay empresas en la base de datos')