# Customer Management API

Este documento describe el módulo de gestión de clientes implementado para el bot de WhatsApp.

## Endpoints

### GET /customers/
Lista todos los clientes de la empresa autenticada.

**Headers:**
```
X-API-Key: your-api-key-here
```

**Parámetros de query:**
- `skip` (opcional): Número de registros a omitir (default: 0)
- `limit` (opcional): Número máximo de registros a devolver (default: 100)

**Ejemplo de curl:**
```bash
curl -X GET "http://localhost:8000/customers/" \
  -H "X-API-Key: your-api-key-here"
```

**Respuesta exitosa:**
```json
[
  {
    "id": 1,
    "name": "Juan Pérez",
    "phone_number": "5491122334455",
    "email": "juan@example.com",
    "address": "Av. Siempre Viva 742",
    "last_message": "2 pizza 1 burger",
    "company_id": 1,
    "created_at": "2025-01-15T10:30:00"
  }
]
```

### GET /customers/{id}
Obtiene los datos de un cliente específico.

**Headers:**
```
X-API-Key: your-api-key-here
```

**Ejemplo de curl:**
```bash
curl -X GET "http://localhost:8000/customers/1" \
  -H "X-API-Key: your-api-key-here"
```

**Respuesta exitosa:**
```json
{
  "id": 1,
  "name": "Juan Pérez",
  "phone_number": "5491122334455",
  "email": "juan@example.com",
  "address": "Av. Siempre Viva 742",
  "last_message": "2 pizza 1 burger",
  "company_id": 1,
  "created_at": "2025-01-15T10:30:00"
}
```

### POST /customers/
Crea un nuevo cliente.

**Headers:**
```
X-API-Key: your-api-key-here
Content-Type: application/json
```

**Body:**
```json
{
  "name": "Ana López",
  "phone_number": "5491199988877",
  "email": "ana@example.com",
  "address": "Calle Falsa 123"
}
```

**Ejemplo de curl:**
```bash
curl -X POST "http://localhost:8000/customers/" \
  -H "X-API-Key: your-api-key-here" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Ana López",
    "phone_number": "5491199988877",
    "email": "ana@example.com",
    "address": "Calle Falsa 123"
  }'
```

**Respuesta exitosa:**
```json
{
  "message": "Cliente creado correctamente",
  "customer_id": 2
}
```

**Errores posibles:**
- `400 Bad Request`: El cliente ya existe (mismo phone_number)
- `401 Unauthorized`: API key inválida

### PUT /customers/{id}
Actualiza un cliente existente.

**Headers:**
```
X-API-Key: your-api-key-here
Content-Type: application/json
```

**Body:**
```json
{
  "name": "Ana López Actualizada",
  "address": "Nueva dirección 456"
}
```

**Ejemplo de curl:**
```bash
curl -X PUT "http://localhost:8000/customers/2" \
  -H "X-API-Key: your-api-key-here" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Ana López Actualizada",
    "address": "Nueva dirección 456"
  }'
```

**Respuesta exitosa:**
```json
{
  "message": "Cliente actualizado correctamente"
}
```

**Errores posibles:**
- `404 Not Found`: Cliente no existe o no pertenece a la empresa
- `400 Bad Request`: Phone number ya existe en otro cliente
- `401 Unauthorized`: API key inválida

### DELETE /customers/{id}
Elimina un cliente.

**Headers:**
```
X-API-Key: your-api-key-here
```

**Ejemplo de curl:**
```bash
curl -X DELETE "http://localhost:8000/customers/2" \
  -H "X-API-Key: your-api-key-here"
```

**Respuesta exitosa:**
```json
{
  "message": "Cliente eliminado correctamente"
}
```

**Errores posibles:**
- `404 Not Found`: Cliente no existe o no pertenece a la empresa
- `401 Unauthorized`: API key inválida

## Validaciones

### Autenticación
- Todos los endpoints requieren el header `X-API-Key`
- Si la API key es inválida, se devuelve HTTP 401 con `{"error": "Invalid API key"}`

### Control de acceso
- Solo se puede acceder a clientes de la empresa autenticada
- Intentar acceder a clientes de otra empresa devuelve HTTP 404

### Unicidad del teléfono
- El `phone_number` debe ser único dentro de cada empresa
- No puede haber dos clientes con el mismo número en la misma empresa
- Se puede reutilizar el mismo número en diferentes empresas

### Campos requeridos
- `name`: Requerido para crear, opcional para actualizar
- `phone_number`: Requerido para crear y actualizar
- `email`: Opcional
- `address`: Opcional

## Ejemplos de uso completo

### 1. Crear empresa y obtener API key
Primero necesitas una empresa con API key. Usa los endpoints de `/companies/` para esto.

### 2. Crear cliente
```bash
curl -X POST "http://localhost:8000/customers/" \
  -H "X-API-Key: tu-api-key-aqui" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "María García",
    "phone_number": "5491187654321",
    "email": "maria@ejemplo.com",
    "address": "Av. Principal 1000"
  }'
```

### 3. Listar clientes
```bash
curl -X GET "http://localhost:8000/customers/" \
  -H "X-API-Key: tu-api-key-aqui"
```

### 4. Actualizar cliente
```bash
curl -X PUT "http://localhost:8000/customers/1" \
  -H "X-API-Key: tu-api-key-aqui" \
  -H "Content-Type: application/json" \
  -d '{
    "address": "Nueva dirección 2000"
  }'
```

### 5. Eliminar cliente
```bash
curl -X DELETE "http://localhost:8000/customers/1" \
  -H "X-API-Key: tu-api-key-aqui"
```

## Notas técnicas

- Los endpoints están documentados automáticamente con FastAPI en `/docs`
- La base de datos se actualizó automáticamente con las nuevas columnas `email` y `address`
- Los números de teléfono ahora son únicos por empresa (no globalmente)
- Todos los campos opcionales pueden ser `null` en la base de datos