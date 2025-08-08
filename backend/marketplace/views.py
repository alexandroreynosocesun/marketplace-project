from flask import Flask, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient
from functools import wraps
from .mongo_utils import (
    insertar_producto, 
    obtener_productos, 
    obtener_producto_por_id,
    actualizar_producto,
    eliminar_producto,
    buscar_productos,
    obtener_productos_por_categoria,
    obtener_productos_por_rango_precio,
    obtener_productos_por_vendedor,
    obtener_info_vendedor,
    test_connection,
    procesar_compra,
    # Funciones de usuario
    registrar_usuario,
    iniciar_sesion,
    verificar_token,
    obtener_usuario_por_id,
    actualizar_perfil_usuario,
    generar_access_token,
    generar_refresh_token,
    token_en_blacklist,
    agregar_token_a_blacklist
)
from .security import SecurityValidator, log_security_event

app = Flask(__name__)
CORS(app)  # Habilitar CORS para todas las rutas

client = MongoClient('mongodb+srv://Alexandro:calamardo@alex.nmh8k.mongodb.net/?retryWrites=true&w=majority&appName=Alex')
db = client["Marketplace"]
productos_collection = db["Productos"]

# Middleware de autenticación
def require_auth(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({
                'success': False,
                'error': 'Token de autorización requerido'
            }), 401
        
        token = auth_header.split(' ')[1]
        token_data = verificar_token(token, "access")
        
        if not token_data['success']:
            return jsonify({
                'success': False,
                'error': token_data['error']
            }), 401
        
        # Agregar datos del usuario a la request
        request.user_id = token_data['user_id']
        request.username = token_data['username']
        
        return f(*args, **kwargs)
    return decorated_function

def process_user_query(user_message, user_id, username):
    """
    Procesa la consulta del usuario y determina la respuesta apropiada.
    Esta función será reemplazada por la integración con n8n.
    """
    user_message_lower = user_message.lower()
    
    # Detectar intención del usuario
    if any(word in user_message_lower for word in ['hola', 'buenos días', 'buenas', 'saludos']):
        return {
            'response': f'¡Hola {username}! 👋 Soy tu asistente de productos. ¿En qué puedo ayudarte hoy?',
            'intent': 'greeting',
            'suggestions': ['Mostrar todos los productos', 'Electrónica', 'Ropa y Accesorios']
        }
    
    elif any(word in user_message_lower for word in ['productos', 'mostrar', 'ver', 'listar']):
        if 'todos' in user_message_lower:
            productos = obtener_productos()  # Sin filtro de vendedor para mostrar todos
            return {
                'response': f'Te muestro todos los productos disponibles ({len(productos)} productos):',
                'products': productos,
                'intent': 'list_all_products'
            }
        else:
            return {
                'response': '¿Qué tipo de productos te interesan? Puedo mostrarte por categoría o buscar algo específico.',
                'intent': 'product_inquiry',
                'suggestions': ['Electrónica', 'Ropa y Accesorios', 'Hogar y Jardín']
            }
    
    elif any(word in user_message_lower for word in ['categoría', 'categoria', 'tipo']):
        # Extraer categoría específica
        categorias = ['electrónica', 'ropa', 'hogar', 'deportes', 'libros', 'salud', 'juguetes', 'automotriz', 'alimentos', 'arte', 'mascotas']
        categoria_encontrada = None
        
        for categoria in categorias:
            if categoria in user_message_lower:
                categoria_encontrada = categoria
                break
        
        if categoria_encontrada:
            # Obtener productos de la categoría específica
            productos = obtener_productos_por_categoria(categoria_encontrada)
            return {
                'response': f'Productos de {categoria_encontrada.capitalize()} ({len(productos)} productos):',
                'products': productos,
                'intent': 'category_search'
            }
        else:
            return {
                'response': '¿De qué categoría te gustaría ver productos?',
                'intent': 'category_inquiry',
                'suggestions': ['Electrónica', 'Ropa y Accesorios', 'Hogar y Jardín']
            }
    
    elif any(word in user_message_lower for word in ['precio', 'barato', 'caro', 'económico']):
        return {
            'response': '¿En qué rango de precios estás interesado? Puedo ayudarte a filtrar productos por precio.',
            'intent': 'price_inquiry',
            'suggestions': ['Menos de $100', '$100 - $500', 'Más de $500']
        }
    
    elif any(word in user_message_lower for word in ['ayuda', 'ayudar', 'soporte']):
        return {
            'response': f'¡Con gusto te ayudo, {username}! Puedo ayudarte a:\n• Buscar productos por nombre o categoría\n• Mostrar todos los productos disponibles\n• Filtrar por precio\n• Dar recomendaciones\n\n¿Qué te gustaría hacer?',
            'intent': 'help',
            'suggestions': ['Mostrar todos los productos', 'Buscar por categoría', 'Ayuda con precios']
        }
    
    else:
        # Búsqueda general
        productos = buscar_productos(user_message)
        # Mostrar todos los productos encontrados (no solo los del usuario actual)
        if productos:
            return {
                'response': f'Encontré {len(productos)} producto(s) que coinciden con tu búsqueda:',
                'products': productos,
                'intent': 'general_search'
            }
        else:
            return {
                'response': f'No encontré productos que coincidan con "{user_message}". ¿Podrías ser más específico o intentar con otros términos?',
                'intent': 'no_results',
                'suggestions': ['Mostrar todos los productos', 'Electrónica', 'Ropa y Accesorios']
            }

# Ruta para probar la conexión con MongoDB
@app.route('/test-connection', methods=['GET'])
def test_db_connection():
    try:
        if test_connection():
            return jsonify({
                'success': True,
                'message': 'Conexión con MongoDB exitosa'
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': 'Error de conexión con MongoDB'
            }), 500
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Ruta para obtener todos los productos
@app.route('/productos', methods=['GET'])
@require_auth
def get_productos():
    try:
        # Parámetros de consulta para filtros
        categoria = request.args.get('categoria')
        precio_min = request.args.get('precio_min')
        precio_max = request.args.get('precio_max')
        busqueda = request.args.get('busqueda')
        
        # Obtener solo los productos del vendedor actual
        if busqueda:
            productos = buscar_productos(busqueda)
        elif categoria:
            productos = obtener_productos_por_categoria(categoria)
        elif precio_min and precio_max:
            productos = obtener_productos_por_rango_precio(precio_min, precio_max)
        else:
            productos = obtener_productos(vendedor_id=request.user_id)
            
        return jsonify({
            'success': True,
            'productos': productos,
            'total': len(productos)
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Ruta para obtener un producto específico por ID
@app.route('/productos/<producto_id>', methods=['GET'])
@require_auth
def get_producto_por_id(producto_id):
    try:
        producto = obtener_producto_por_id(producto_id)
        
        if producto:
            return jsonify({
                'success': True,
                'producto': producto
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': 'Producto no encontrado'
            }), 404
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Ruta para agregar un nuevo producto
@app.route('/productos', methods=['POST'])
@require_auth
def agregar_producto():
    try:
        data = request.get_json()
        
        if not data:
            log_security_event("MISSING_DATA", "No se proporcionaron datos", request.user_id)
            return jsonify({
                'success': False,
                'error': 'No se proporcionaron datos'
            }), 400
        
        # Sanitizar datos de entrada
        sanitized_data = SecurityValidator.sanitize_product_data(data)
        
        nombre = sanitized_data.get('nombre')
        precio = sanitized_data.get('precio', 0)
        descripcion = sanitized_data.get('descripcion')
        categoria = sanitized_data.get('categoria')
        
        if not nombre or not precio:
            log_security_event("MISSING_REQUIRED_FIELDS", "Faltan nombre o precio", request.user_id)
            return jsonify({
                'success': False,
                'error': 'Se requiere nombre y precio'
            }), 400
        
        if precio <= 0:
            log_security_event("INVALID_PRICE", f"Precio inválido: {precio}", request.user_id)
            return jsonify({
                'success': False,
                'error': 'El precio debe ser mayor a 0'
            }), 400
        
        # Validar stock
        stock = sanitized_data.get('stock', 0)
        if stock < 0:
            log_security_event("INVALID_STOCK", f"Stock inválido: {stock}", request.user_id)
            return jsonify({
                'success': False,
                'error': 'El stock no puede ser negativo'
            }), 400
        
        producto_id = insertar_producto(
            nombre=nombre,
            precio=precio,
            descripcion=descripcion,
            categoria=categoria,
            vendedor=request.user_id,
            stock=stock,
            imagen=sanitized_data.get('imagen')
        )
        
        if producto_id:
            return jsonify({
                'success': True,
                'message': 'Producto agregado exitosamente',
                'producto_id': producto_id
            }), 201
        else:
            return jsonify({
                'success': False,
                'error': 'No se pudo agregar el producto'
            }), 500
            
    except Exception as e:
        log_security_event("PRODUCT_CREATION_ERROR", str(e), request.user_id)
        return jsonify({
            'success': False,
            'error': 'Error interno del servidor'
        }), 500

# Ruta para actualizar un producto
@app.route('/productos/<producto_id>', methods=['PUT'])
@require_auth
def actualizar_producto_route(producto_id):
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'No se proporcionaron datos para actualizar'
            }), 400
        
        # Validar que el producto existe
        producto_existente = obtener_producto_por_id(producto_id)
        if not producto_existente:
            return jsonify({
                'success': False,
                'error': 'Producto no encontrado'
            }), 404
        
        # Verificar que el usuario es el dueño del producto
        if producto_existente.get('vendedor') != request.user_id:
            return jsonify({
                'success': False,
                'error': 'No tienes permiso para modificar este producto'
            }), 403
        
        # Actualizar el producto
        actualizado = actualizar_producto(producto_id, data)
        
        if actualizado:
            return jsonify({
                'success': True,
                'message': 'Producto actualizado exitosamente'
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': 'No se pudo actualizar el producto'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Ruta para eliminar un producto
@app.route('/productos/<producto_id>', methods=['DELETE'])
@require_auth
def eliminar_producto_route(producto_id):
    try:
        # Validar que el producto existe
        producto_existente = obtener_producto_por_id(producto_id)
        if not producto_existente:
            return jsonify({
                'success': False,
                'error': 'Producto no encontrado'
            }), 404
        
        # Verificar que el usuario es el dueño del producto
        if producto_existente.get('vendedor') != request.user_id:
            return jsonify({
                'success': False,
                'error': 'No tienes permiso para eliminar este producto'
            }), 403
        
        # Eliminar el producto
        eliminado = eliminar_producto(producto_id)
        
        if eliminado:
            return jsonify({
                'success': True,
                'message': 'Producto eliminado exitosamente'
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': 'No se pudo eliminar el producto'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Ruta de búsqueda específica
@app.route('/productos/buscar', methods=['GET'])
@require_auth
def buscar_productos_endpoint():
    q = request.args.get('q', '')
    print(f"Buscando: {q}")
    productos = buscar_productos(q)
    print(f"Encontrados: {productos}")
    return jsonify({
        'success': True,
        'productos': productos
    }), 200

# Ruta para obtener productos de un vendedor específico
@app.route('/productos/vendedor/<vendedor_id>', methods=['GET'])
@require_auth
def get_productos_por_vendedor(vendedor_id):
    try:
        productos = obtener_productos_por_vendedor(vendedor_id)
        info_vendedor = obtener_info_vendedor(vendedor_id)
        
        return jsonify({
            'success': True,
            'productos': productos,
            'total': len(productos),
            'vendedor': info_vendedor
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Ruta para obtener mis productos (del usuario actual)
@app.route('/productos/mis-productos', methods=['GET'])
@require_auth
def get_mis_productos():
    try:
        productos = obtener_productos_por_vendedor(request.user_id)
        
        return jsonify({
            'success': True,
            'productos': productos,
            'total': len(productos)
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Ruta para interactuar con n8n
@app.route('/chat/process', methods=['POST'])
@require_auth
def process_chat_message():
    try:
        data = request.get_json()
        user_message = data.get('message', '')
        user_id = request.user_id
        username = request.username
        # Extraer token del header para pasarlo a n8n cuando haga llamadas al backend
        auth_header = request.headers.get('Authorization', '')
        user_token = auth_header.split(' ')[1] if auth_header.startswith('Bearer ') else None
        
        print(f"=== Procesando mensaje de chat ===")
        print(f"Usuario: {username} (ID: {user_id})")
        print(f"Mensaje: {user_message}")
        
        # Intentar procesar con n8n, con fallback a procesamiento local
        try:
            from .n8n_integration import process_with_n8n_fallback
            response_data = process_with_n8n_fallback(
                user_message,
                user_id,
                username,
                process_user_query,
                user_token
            )
        except ImportError:
            # Si no está disponible n8n_integration, usar procesamiento local
            print("n8n_integration no disponible, usando procesamiento local")
            response_data = process_user_query(user_message, user_id, username)
        
        return jsonify({
            'success': True,
            'response': response_data['response'],
            'products': response_data.get('products', []),
            'suggestions': response_data.get('suggestions', []),
            'intent': response_data.get('intent', 'general')
        }), 200
        
    except Exception as e:
        print(f"Error procesando mensaje de chat: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Rutas de autenticación
@app.route('/auth/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        
        # Validar campos requeridos
        required_fields = ['username', 'password', 'email', 'fullName', 'phone', 'address']
        for field in required_fields:
            if not data.get(field):
                return jsonify({
                    'success': False,
                    'error': f'El campo {field} es requerido'
                }), 400
        
        # Registrar usuario
        resultado = registrar_usuario(
            data['username'],
            data['password'],
            data['email'],
            data['fullName'],
            data['phone'],
            data['address']
        )
        
        if resultado['success']:
            return jsonify(resultado), 201
        else:
            return jsonify(resultado), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/auth/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        
        # Validar campos requeridos
        if not data.get('username') or not data.get('password'):
            return jsonify({
                'success': False,
                'error': 'Usuario y contraseña son requeridos'
            }), 400
        
        # Iniciar sesión
        resultado = iniciar_sesion(data['username'], data['password'])
        
        if resultado['success']:
            return jsonify(resultado), 200
        else:
            return jsonify(resultado), 401
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/auth/refresh', methods=['POST'])
def refresh_token():
    try:
        data = request.get_json()
        refresh_token = data.get('refresh_token')
        
        if not refresh_token:
            return jsonify({
                'success': False,
                'error': 'Refresh token requerido'
            }), 400
        
        # Verificar refresh token
        token_data = verificar_token(refresh_token, "refresh")
        if not token_data['success']:
            return jsonify(token_data), 401
        
        # Obtener usuario
        usuario = obtener_usuario_por_id(token_data['user_id'])
        if not usuario:
            return jsonify({
                'success': False,
                'error': 'Usuario no encontrado'
            }), 404
        
        # Generar nuevo access token
        access_token = generar_access_token(usuario)
        
        return jsonify({
            'success': True,
            'access_token': access_token
        }), 200
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/auth/logout', methods=['POST'])
@require_auth
def logout():
    try:
        auth_header = request.headers.get('Authorization')
        token = auth_header.split(' ')[1]
        
        # Agregar token a la blacklist
        if agregar_token_a_blacklist(token):
            return jsonify({
                'success': True,
                'message': 'Sesión cerrada exitosamente'
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': 'Error al cerrar sesión'
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/auth/validate', methods=['GET'])
@require_auth
def validate_token():
    """Validar si el token actual es válido"""
    return jsonify({
        'success': True,
        'message': 'Token válido',
        'user_id': request.user_id,
        'username': request.username
    }), 200

@app.route('/auth/profile', methods=['GET'])
@require_auth
def get_profile():
    try:
        # Obtener datos del usuario
        usuario = obtener_usuario_por_id(request.user_id)
        
        if usuario:
            return jsonify({
                'success': True,
                'user': usuario
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': 'Usuario no encontrado'
            }), 404
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/auth/profile', methods=['PUT'])
@require_auth
def update_profile():
    try:
        data = request.get_json()
        
        # Actualizar perfil
        resultado = actualizar_perfil_usuario(request.user_id, data)
        
        if resultado['success']:
            return jsonify(resultado), 200
        else:
            return jsonify(resultado), 400
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/compras/procesar', methods=['POST'])
@require_auth
def procesar_compra_endpoint():
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                'success': False,
                'error': 'Datos de compra requeridos'
            }), 400
        
        # Validar datos requeridos
        required_fields = ['producto_id', 'cantidad', 'datos_compra']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Campo requerido: {field}'
                }), 400
        
        producto_id = data['producto_id']
        cantidad = int(data['cantidad'])
        datos_compra = data['datos_compra']
        
        # Validar cantidad
        if cantidad <= 0:
            return jsonify({
                'success': False,
                'error': 'La cantidad debe ser mayor a 0'
            }), 400
        
        # Procesar la compra
        success, result = procesar_compra(
            producto_id=producto_id,
            cantidad=cantidad,
            comprador_id=request.user_id,
            datos_compra=datos_compra
        )
        
        if success:
            return jsonify({
                'success': True,
                'message': result['mensaje'],
                'data': result
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': result
            }), 400
            
    except ValueError:
        return jsonify({
            'success': False,
            'error': 'Cantidad inválida'
        }), 400
    except Exception as e:
        print(f"Error al procesar compra: {e}")
        return jsonify({
            'success': False,
            'error': 'Error interno del servidor'
        }), 500

# Ruta de prueba para verificar que la API funciona
@app.route('/', methods=['GET'])
def home():
    return jsonify({
        'message': 'API del Marketplace funcionando correctamente',
        'endpoints': {
            'GET /productos': 'Obtener todos los productos',
            'GET /productos/<id>': 'Obtener producto por ID',
            'POST /productos': 'Agregar un nuevo producto',
            'PUT /productos/<id>': 'Actualizar un producto',
            'DELETE /productos/<id>': 'Eliminar un producto',
            'GET /productos/buscar?q=<termino>': 'Buscar productos',
            'GET /productos?categoria=<cat>': 'Filtrar por categoría',
            'GET /productos?precio_min=<min>&precio_max=<max>': 'Filtrar por rango de precio'
        }
    }), 200

# Manejo de errores 404
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'error': 'Endpoint no encontrado'
    }), 404

# Manejo de errores 500
@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'success': False,
        'error': 'Error interno del servidor'
    }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

