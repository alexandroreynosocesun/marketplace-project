# Integración con n8n para Chatbot IA

## 🚀 Configuración de n8n con Docker

### 1. Verificar Docker
```bash
docker --version
```

### 2. Iniciar n8n (solo)
```bash
# Opción 1: Usar el script automático
start-n8n.bat

# Opción 2: Comando manual
docker-compose up n8n
```

### 3. Iniciar Marketplace Completo
```bash
# Opción 1: Usar el script automático
start-marketplace.bat

# Opción 2: Comando manual
docker-compose up
```

### 4. Acceder a los servicios
- **Frontend**: http://localhost:5173
- **Backend**: http://localhost:5000
- **n8n**: http://localhost:5678
  - **Usuario**: admin
  - **Contraseña**: marketplace123

### 5. Detener servicios
```bash
# Detener solo n8n
stop-n8n.bat

# Detener todo el marketplace
stop-marketplace.bat

# Comando manual
docker-compose down
```

## 🔧 Flujo de Trabajo para el Chatbot

### Nodo 1: Webhook Trigger
- **Tipo**: Webhook
- **Método**: POST
- **URL**: `/chatbot-webhook`
- **Datos de entrada**:
  ```json
  {
    "message": "string",
    "user_id": "string",
    "username": "string",
    "timestamp": "datetime"
  }
  ```

### Nodo 2: Análisis de Intención (IA)
- **Tipo**: HTTP Request
- **Método**: POST
- **URL**: `https://api.openai.com/v1/chat/completions`
- **Headers**:
  ```
  Authorization: Bearer YOUR_OPENAI_API_KEY
  Content-Type: application/json
  ```
- **Body**:
  ```json
  {
    "model": "gpt-3.5-turbo",
    "messages": [
      {
        "role": "system",
        "content": "Eres un asistente de productos para un marketplace. Analiza la intención del usuario y responde de manera útil."
      },
      {
        "role": "user",
        "content": "{{$json.message}}"
      }
    ],
    "max_tokens": 150
  }
  ```

### Nodo 3: Búsqueda de Productos
- **Tipo**: HTTP Request
- **Método**: GET
- **URL**: `http://localhost:5000/productos/buscar?q={{$json.intent}}`
- **Headers**:
  ```
  Authorization: Bearer {{$json.user_token}}
  ```

### Nodo 4: Generación de Respuesta
- **Tipo**: HTTP Request
- **Método**: POST
- **URL**: `https://api.openai.com/v1/chat/completions`
- **Body**:
  ```json
  {
    "model": "gpt-3.5-turbo",
    "messages": [
      {
        "role": "system",
        "content": "Genera una respuesta natural basada en los productos encontrados."
      },
      {
        "role": "user",
        "content": "Productos: {{$json.products}}, Pregunta: {{$json.message}}"
      }
    ]
  }
  ```

### Nodo 5: Respuesta al Frontend
- **Tipo**: HTTP Request
- **Método**: POST
- **URL**: `http://localhost:5000/chat/response`
- **Body**:
  ```json
  {
    "user_id": "{{$json.user_id}}",
    "response": "{{$json.ai_response}}",
    "products": "{{$json.products}}",
    "suggestions": "{{$json.suggestions}}"
  }
  ```

## 🔄 Integración con el Backend

### Modificar `process_user_query` en `views.py`:

```python
def process_user_query_with_n8n(user_message, user_id, username):
    """
    Procesa la consulta usando n8n
    """
    try:
        # Enviar a n8n webhook
        n8n_response = requests.post(
            'http://localhost:5678/webhook/chatbot',
            json={
                'message': user_message,
                'user_id': user_id,
                'username': username,
                'timestamp': datetime.utcnow().isoformat()
            },
            timeout=10
        )
        
        if n8n_response.status_code == 200:
            return n8n_response.json()
        else:
            # Fallback al procesamiento local
            return process_user_query(user_message, user_id, username)
            
    except Exception as e:
        print(f"Error con n8n: {e}")
        # Fallback al procesamiento local
        return process_user_query(user_message, user_id, username)
```

## 🤖 Funcionalidades IA Avanzadas

### 1. Recomendaciones Personalizadas
- Analizar historial de búsquedas del usuario
- Sugerir productos similares
- Crear recomendaciones basadas en preferencias

### 2. Análisis de Sentimiento
- Detectar emociones en las consultas
- Adaptar respuestas según el estado de ánimo
- Ofrecer soporte emocional cuando sea necesario

### 3. Aprendizaje Continuo
- Guardar interacciones exitosas
- Mejorar respuestas basadas en feedback
- Crear base de conocimiento dinámica

### 4. Integración con APIs Externas
- Precios de competencia
- Información de productos
- Noticias del mercado
- Tendencias de búsqueda

## 📊 Monitoreo y Analytics

### Métricas a Rastrear:
- Tiempo de respuesta
- Tasa de satisfacción
- Consultas más comunes
- Productos más buscados
- Conversiones de chat a compra

### Dashboard de n8n:
- Estado de los flujos
- Errores y excepciones
- Rendimiento del sistema
- Uso de recursos

## 🔐 Seguridad

### Consideraciones:
- Validar tokens de autenticación
- Sanitizar inputs del usuario
- Limitar rate limiting
- Encriptar datos sensibles
- Logs de auditoría

## 🚀 Próximos Pasos

1. **Configurar n8n** con el flujo básico
2. **Integrar OpenAI** para análisis de intención
3. **Conectar con APIs** de productos externos
4. **Implementar recomendaciones** personalizadas
5. **Crear dashboard** de analytics
6. **Optimizar respuestas** basadas en feedback
