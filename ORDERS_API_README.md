# Orders Management API

Este documento describe el módulo de gestión de pedidos implementado para el bot de WhatsApp.

## Endpoints Implementados

### GET /orders/
Lista todos los pedidos de la empresa autenticada.

**Headers:**
```
X-API-Key: your-api-key-here
```

**Parámetros de query:**
- `skip` (opcional): Número de registros a omitir (default: 0)
- `limit` (opcional): Número máximo de registros a devolver (default: 100)

**Ejemplo de curl:**
```bash
curl -X GET "http://localhost:8000/orders/" \
  -H "X-API-Key: your-api-key-here"
```

**Respuesta exitosa:**
```json
[
  {
    "id": 1,
    "customer": "Juan Pérez",
    "total": 3500.0,
    "status": "pending",
    "created_at": "2025-10-26T16:00:00Z"
  },
  {
    "id": 2,
    "customer": "Ana López",
    "total": 2200.0,
    "status": "completed",
    "created_at": "2025-10-26T15:40:00Z"
  }
]
```

**Errores posibles:**
- `401 Unauthorized`: API key inválida
- `500 Internal Server Error`: Error en la base de datos

### GET /orders/{id}
Obtiene los detalles completos de un pedido específico.

**Headers:**
```
X-API-Key: your-api-key-here
```

**Ejemplo de curl:**
```bash
curl -X GET "http://localhost:8000/orders/1" \
  -H "X-API-Key: your-api-key-here"
```

**Respuesta exitosa:**
```json
{
  "id": 1,
  "customer": {
    "id": 1,
    "name": "Juan Pérez",
    "phone_number": "5491122334455"
  },
  "items": [
    {
      "product": "Pizza Margherita",
      "quantity": 2,
      "price": 1200.0
    },
    {
      "product": "Hamburguesa",
      "quantity": 1,
      "price": 1100.0
    }
  ],
  "total": 3500.0,
  "status": "pending",
  "created_at": "2025-10-26T16:00:00Z"
}
```

**Errores posibles:**
- `404 Not Found`: Pedido no existe o no pertenece a la empresa
- `401 Unauthorized`: API key inválida

### PUT /orders/{id}
Actualiza el estado de un pedido específico.

**Headers:**
```
X-API-Key: your-api-key-here
Content-Type: application/json
```

**Body:**
```json
{
  "status": "completed"
}
```

**Ejemplo de curl:**
```bash
curl -X PUT "http://localhost:8000/orders/1" \
  -H "X-API-Key: your-api-key-here" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "completed"
  }'
```

**Respuesta exitosa:**
```json
{
  "message": "Estado del pedido actualizado correctamente",
  "order_id": 1,
  "new_status": "completed"
}
```

**Estados permitidos:**
- `pending`: Pedido pendiente
- `in_progress`: Pedido en preparación
- `completed`: Pedido completado
- `cancelled`: Pedido cancelado

**Errores posibles:**
- `404 Not Found`: Pedido no existe
- `403 Forbidden`: Pedido no pertenece a la empresa
- `400 Bad Request`: Estado no válido
- `401 Unauthorized`: API key inválida

## Validaciones y Seguridad

### Autenticación
- Todos los endpoints requieren el header `X-API-Key`
- Si la API key es inválida, se devuelve HTTP 401 con `{"error": "Invalid API key"}`

### Control de acceso
- Solo se puede acceder a pedidos de la empresa autenticada
- Intentar acceder a pedidos de otra empresa devuelve HTTP 404
- Solo se puede modificar pedidos de la empresa autenticada

### Estados de pedido
- Los estados están validados y restringidos a: `["pending", "in_progress", "completed", "cancelled"]`
- El estado se valida automáticamente en el schema Pydantic

## Ejemplos de uso completo

### 1. Listar pedidos
```bash
curl -X GET "http://localhost:8000/orders/" \
  -H "X-API-Key: tu-api-key-aqui"
```

### 2. Ver detalle de un pedido
```bash
curl -X GET "http://localhost:8000/orders/1" \
  -H "X-API-Key: tu-api-key-aqui"
```

### 3. Actualizar estado de un pedido
```bash
curl -X PUT "http://localhost:8000/orders/1" \
  -H "X-API-Key: tu-api-key-aqui" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "in_progress"
  }'
```

### 4. Marcar pedido como completado
```bash
curl -X PUT "http://localhost:8000/orders/1" \
  -H "X-API-Key: tu-api-key-aqui" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "completed"
  }'
```

## Notas técnicas

- Los endpoints están documentados automáticamente con FastAPI en `/docs`
- La respuesta incluye información completa del cliente y productos con precios
- Los pedidos se filtran automáticamente por empresa usando la API key
- Se implementaron validaciones robustas para manejar datos inconsistentes en la base de datos
- Los errores de base de datos se manejan correctamente con mensajes descriptivos

## Solución de problemas

### Problemas encontrados durante el desarrollo:

1. **Datos inconsistentes en la base de datos**: Algunos pedidos tenían `customer_id` que no correspondían a clientes existentes. Se implementaron verificaciones adicionales para manejar estos casos.

2. **Conflictos de rutas**: FastAPI interpretaba rutas como `/test` como parámetros de ruta `/{order_id}`. Se solucionó ordenando correctamente los endpoints.

3. **Errores de serialización**: Se implementaron try-catch blocks para manejar errores de base de datos y proporcionar mensajes de error descriptivos.

4. **Validación de empresa**: Se agregaron verificaciones para asegurar que los clientes y pedidos pertenecen a la empresa autenticada.

### Para usar en producción:

1. Asegurarse de que la base de datos tenga datos consistentes
2. Configurar correctamente las API keys de las empresas
3. Verificar que todos los clientes y productos estén asociados correctamente a empresas
4. Usar el endpoint `/docs` de FastAPI para ver la documentación interactiva

## Archivos modificados

- `app/schemas.py`: Agregados schemas `OrderUpdate`, `OrderListItem`, `OrderDetail`, `OrderItemDetail`, `CustomerSummary`
- `app/routes/orders.py`: Implementados todos los endpoints con validaciones y manejo de errores
- `app/models.py`: Modelos ya existentes (Order, OrderItem, Customer, Product, Company)
- `app/crud.py`: Funciones CRUD ya existentes

## Próximos pasos

- Implementar paginación más robusta
- Agregar filtros por estado, fecha, cliente
- Implementar notificaciones automáticas cuando cambie el estado de un pedido
- Agregar métricas y reportes de pedidos