from pymongo import MongoClient
from bson import ObjectId
import os
import bcrypt
import jwt
import re
from datetime import datetime, timedelta
from .security import SecurityValidator, log_security_event

# Configuración de la conexión
MONGO_URI = os.environ.get("MONGO_URI", "mongodb+srv://Alexandro:calamardo@alex.nmh8k.mongodb.net/?retryWrites=true&w=majority&appName=Alex")
client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
db = client["Marketplace"]
productos_collection = db["Productos"]
usuarios_collection = db["Usuarios"]

# Crear colección TokensBlacklist si no existe
try:
    if "TokensBlacklist" not in db.list_collection_names():
        db.create_collection("TokensBlacklist")
except Exception as e:
    print(f"Error al crear colección TokensBlacklist: {e}")

tokens_blacklist = db["TokensBlacklist"]

# Clave secreta para JWT (en producción debería estar en variables de entorno)
JWT_SECRET = os.environ.get("JWT_SECRET", "tu_clave_secreta_super_segura_cambiala_en_produccion")
JWT_REFRESH_SECRET = os.environ.get("JWT_REFRESH_SECRET", "tu_clave_refresh_secreta_cambiala_en_produccion")

def test_connection():
    try:
        client.admin.command('ping')
        return True
    except Exception as e:
        print(f"Error de conexión: {e}")
        return False

def validar_password(password):
    """Validar que la contraseña cumpla con los requisitos de seguridad"""
    if len(password) < 8:
        return False, "La contraseña debe tener al menos 8 caracteres"
    
    if not re.search(r"[A-Z]", password):
        return False, "La contraseña debe contener al menos una mayúscula"
    
    if not re.search(r"[a-z]", password):
        return False, "La contraseña debe contener al menos una minúscula"
    
    if not re.search(r"\d", password):
        return False, "La contraseña debe contener al menos un número"
    
    return True, "Contraseña válida"

def validar_email(email):
    """Validar formato de email"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validar_username(username):
    """Validar formato de username"""
    if len(username) < 3:
        return False, "El nombre de usuario debe tener al menos 3 caracteres"
    
    if not re.match(r'^[a-zA-Z0-9_]+$', username):
        return False, "El nombre de usuario solo puede contener letras, números y guiones bajos"
    
    return True, "Username válido"

def insertar_producto(nombre, precio, descripcion=None, categoria=None, vendedor=None, stock=0, imagen=None):
    try:
        # Sanitizar datos de entrada
        producto_data = {
            "nombre": nombre,
            "precio": precio,
            "descripcion": descripcion,
            "categoria": categoria,
            "vendedor": vendedor,
            "stock": stock,
            "imagen": imagen
        }
        
        sanitized_data = SecurityValidator.sanitize_product_data(producto_data)
        
        # Validar datos requeridos
        if not sanitized_data.get('nombre'):
            log_security_event("INVALID_PRODUCT_DATA", "Nombre de producto vacío o inválido")
            return None
        
        if sanitized_data.get('precio', 0) <= 0:
            log_security_event("INVALID_PRODUCT_DATA", "Precio inválido")
            return None
        
        # Validación adicional: verificar que no contenga XSS después de sanitización
        for field in ['nombre', 'descripcion', 'categoria']:
            if sanitized_data.get(field):
                # Si el campo está vacío después de sanitización, rechazar
                if not sanitized_data[field].strip():
                    log_security_event("XSS_DETECTED", f"XSS detectado en campo {field}")
                    return None
        
        # Agregar timestamps
        sanitized_data["fecha_creacion"] = datetime.utcnow()
        sanitized_data["fecha_actualizacion"] = datetime.utcnow()
        
        # Remover campos None
        producto = {k: v for k, v in sanitized_data.items() if v is not None}
        
        resultado = productos_collection.insert_one(producto)
        return str(resultado.inserted_id)
    except Exception as e:
        log_security_event("PRODUCT_INSERTION_ERROR", str(e))
        print(f"Error al insertar producto: {e}")
        return None

def obtener_productos(vendedor_id=None):
    try:
        query = {}
        if vendedor_id:
            query["vendedor"] = vendedor_id
            
        productos = []
        for p in productos_collection.find(query):
            p["_id"] = str(p["_id"])
            # Agregar información del vendedor si existe
            if p.get("vendedor"):
                info_vendedor = obtener_info_vendedor(p["vendedor"])
                if info_vendedor:
                    p["vendedor_info"] = info_vendedor
            productos.append(p)
        return productos
    except Exception as e:
        print(f"Error al obtener productos: {e}")
        return []

def obtener_producto_por_id(producto_id):
    try:
        if not ObjectId.is_valid(producto_id):
            return None
        producto = productos_collection.find_one({"_id": ObjectId(producto_id)})
        if producto:
            producto["_id"] = str(producto["_id"])
        return producto
    except Exception as e:
        print(f"Error al obtener producto por ID: {e}")
        return None

def actualizar_producto(producto_id, datos_actualizados):
    try:
        if not ObjectId.is_valid(producto_id):
            return False
        campos_validos = ["nombre", "precio", "descripcion", "categoria"]
        datos = {k: v for k, v in datos_actualizados.items() if k in campos_validos}
        if "precio" in datos:
            datos["precio"] = float(datos["precio"])
        resultado = productos_collection.update_one({"_id": ObjectId(producto_id)}, {"$set": datos})
        return resultado.modified_count > 0
    except Exception as e:
        print(f"Error al actualizar producto: {e}")
        return False

def eliminar_producto(producto_id):
    try:
        if not ObjectId.is_valid(producto_id):
            return False
        resultado = productos_collection.delete_one({"_id": ObjectId(producto_id)})
        return resultado.deleted_count > 0
    except Exception as e:
        print(f"Error al eliminar producto: {e}")
        return False

def buscar_productos(termino):
    try:
        # Sanitizar y validar término de búsqueda
        if not SecurityValidator.validate_search_query(termino):
            log_security_event("INVALID_SEARCH_QUERY", f"Query inválida: {termino}")
            return []
        
        sanitized_term = SecurityValidator.sanitize_search_query(termino)
        if not sanitized_term:
            log_security_event("EMPTY_SEARCH_QUERY", "Query vacía después de sanitización")
            return []
        
        # Validación adicional: solo permitir letras, números y espacios
        if not re.match(r'^[a-zA-Z0-9\s]+$', sanitized_term):
            log_security_event("INVALID_CHARS_IN_QUERY", f"Caracteres inválidos en query: {sanitized_term}")
            return []
        
        query = {
            "$or": [
                {"nombre": {"$regex": sanitized_term, "$options": "i"}},
                {"descripcion": {"$regex": sanitized_term, "$options": "i"}},
                {"categoria": {"$regex": sanitized_term, "$options": "i"}}
            ]
        }
        productos = []
        for p in productos_collection.find(query):
            p["_id"] = str(p["_id"])
            # Agregar información del vendedor si existe
            if p.get("vendedor"):
                info_vendedor = obtener_info_vendedor(p["vendedor"])
                if info_vendedor:
                    p["vendedor_info"] = info_vendedor
            productos.append(p)
        return productos
    except Exception as e:
        log_security_event("SEARCH_ERROR", str(e))
        print(f"Error al buscar productos: {e}")
        return []

def obtener_productos_por_categoria(categoria):
    try:
        productos = []
        for p in productos_collection.find({"categoria": categoria}):
            p["_id"] = str(p["_id"])
            # Agregar información del vendedor si existe
            if p.get("vendedor"):
                info_vendedor = obtener_info_vendedor(p["vendedor"])
                if info_vendedor:
                    p["vendedor_info"] = info_vendedor
            productos.append(p)
        return productos
    except Exception as e:
        print(f"Error al obtener productos por categoría: {e}")
        return []

def obtener_productos_por_rango_precio(precio_min, precio_max):
    try:
        query = {
            "precio": {
                "$gte": float(precio_min),
                "$lte": float(precio_max)
            }
        }
        productos = []
        for p in productos_collection.find(query):
            p["_id"] = str(p["_id"])
            productos.append(p)
        return productos
    except Exception as e:
        print(f"Error al obtener productos por rango de precio: {e}")
        return []

def obtener_productos_por_vendedor(vendedor_id):
    """Obtener productos de un vendedor específico"""
    try:
        productos = []
        for p in productos_collection.find({"vendedor": vendedor_id}):
            p["_id"] = str(p["_id"])
            productos.append(p)
        return productos
    except Exception as e:
        print(f"Error al obtener productos por vendedor: {e}")
        return []

def obtener_info_vendedor(vendedor_id):
    """Obtener información del vendedor para mostrar en los productos"""
    try:
        usuario = obtener_usuario_por_id(vendedor_id)
        if usuario:
            return {
                "vendedor_id": vendedor_id,
                "vendedor_nombre": usuario.get("fullName", usuario.get("username", "Vendedor")),
                "vendedor_username": usuario.get("username", "")
            }
        return None
    except Exception as e:
        print(f"Error al obtener información del vendedor: {e}")
        return None

def registrar_usuario(username, password, email, fullName, phone, address):
    try:
        # Validaciones
        username_valid, username_msg = validar_username(username)
        if not username_valid:
            return {"success": False, "error": username_msg}
        
        password_valid, password_msg = validar_password(password)
        if not password_valid:
            return {"success": False, "error": password_msg}
        
        if not validar_email(email):
            return {"success": False, "error": "Formato de email inválido"}
        
        # Verificar si el usuario ya existe
        usuario_existente = usuarios_collection.find_one({"username": username})
        if usuario_existente:
            return {"success": False, "error": "El nombre de usuario ya existe"}
        
        # Verificar si el email ya existe
        email_existente = usuarios_collection.find_one({"email": email})
        if email_existente:
            return {"success": False, "error": "El email ya está registrado"}
        
        # Encriptar contraseña
        salt = bcrypt.gensalt()
        password_hash = bcrypt.hashpw(password.encode('utf-8'), salt)
        
        # Crear usuario
        usuario = {
            "username": username,
            "password": password_hash,
            "email": email,
            "fullName": fullName,
            "phone": phone,
            "address": address,
            "fecha_registro": datetime.utcnow(),
            "rol": "usuario",
            "activo": True,
            "ultimo_login": None
        }
        
        resultado = usuarios_collection.insert_one(usuario)
        usuario["_id"] = str(resultado.inserted_id)
        
        # Generar tokens
        access_token = generar_access_token(usuario)
        refresh_token = generar_refresh_token(usuario)
        
        return {
            "success": True,
            "message": "Usuario registrado exitosamente",
            "access_token": access_token,
            "refresh_token": refresh_token,
            "user": {
                "username": usuario["username"],
                "email": usuario["email"],
                "fullName": usuario["fullName"],
                "phone": usuario["phone"],
                "address": usuario["address"]
            }
        }
    except Exception as e:
        print(f"Error al registrar usuario: {e}")
        return {"success": False, "error": "Error interno del servidor"}

def iniciar_sesion(username, password):
    try:
        print(f"Intentando iniciar sesión para usuario: {username}")
        
        # Buscar usuario
        usuario = usuarios_collection.find_one({"username": username})
        if not usuario:
            print(f"Usuario no encontrado: {username}")
            return {"success": False, "error": "Usuario o contraseña incorrectos"}
        
        # Verificar si el usuario está activo
        if not usuario.get("activo", True):
            print(f"Usuario deshabilitado: {username}")
            return {"success": False, "error": "Cuenta deshabilitada"}
        
        # Verificar contraseña
        try:
            stored_password = usuario["password"]
            if isinstance(stored_password, dict) and "buffer" in stored_password:
                # Si la contraseña está almacenada como Binary
                stored_password = stored_password["buffer"]
            
            password_matches = bcrypt.checkpw(
                password.encode('utf-8'),
                stored_password if isinstance(stored_password, bytes) else bytes(stored_password)
            )
            
            if not password_matches:
                print(f"Contraseña incorrecta para usuario: {username}")
                return {"success": False, "error": "Usuario o contraseña incorrectos"}
                
        except Exception as e:
            print(f"Error al verificar contraseña: {e}")
            return {"success": False, "error": "Error al verificar credenciales"}
        
        print(f"Contraseña verificada correctamente para usuario: {username}")
        
        # Actualizar último login
        usuarios_collection.update_one(
            {"_id": usuario["_id"]},
            {"$set": {"ultimo_login": datetime.utcnow()}}
        )
        
        # Generar tokens
        access_token = generar_access_token(usuario)
        refresh_token = generar_refresh_token(usuario)
        
        print(f"Tokens generados para usuario: {username}")
        
        return {
            "success": True,
            "message": "Inicio de sesión exitoso",
            "access_token": access_token,
            "refresh_token": refresh_token,
            "user": {
                "username": usuario["username"],
                "email": usuario["email"],
                "fullName": usuario["fullName"],
                "phone": usuario["phone"],
                "address": usuario["address"]
            }
        }
    except Exception as e:
        print(f"Error al iniciar sesión: {e}")
        return {"success": False, "error": "Error interno del servidor"}

def generar_access_token(usuario):
    """Generar token de acceso (corta duración)"""
    payload = {
        "user_id": str(usuario["_id"]),
        "username": usuario["username"],
        "type": "access",
        "exp": datetime.utcnow() + timedelta(hours=1)  # 1 hora
    }
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")

def generar_refresh_token(usuario):
    """Generar token de refresco (larga duración)"""
    payload = {
        "user_id": str(usuario["_id"]),
        "username": usuario["username"],
        "type": "refresh",
        "exp": datetime.utcnow() + timedelta(days=30)  # 30 días
    }
    return jwt.encode(payload, JWT_REFRESH_SECRET, algorithm="HS256")

def verificar_token(token, token_type="access"):
    try:
        # Verificar si el token está en la blacklist
        if token_en_blacklist(token):
            return {"success": False, "error": "Token inválido"}
        
        # Decodificar token
        if token_type == "access":
            payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        else:
            payload = jwt.decode(token, JWT_REFRESH_SECRET, algorithms=["HS256"])
        
        # Verificar tipo de token
        if payload.get("type") != token_type:
            return {"success": False, "error": "Tipo de token inválido"}
        
        return {
            "success": True, 
            "user_id": payload["user_id"], 
            "username": payload["username"]
        }
    except jwt.ExpiredSignatureError:
        return {"success": False, "error": "Token expirado"}
    except jwt.InvalidTokenError:
        return {"success": False, "error": "Token inválido"}

def token_en_blacklist(token):
    """Verificar si un token está en la blacklist"""
    return tokens_blacklist.find_one({"token": token}) is not None

def agregar_token_a_blacklist(token):
    """Agregar token a la blacklist"""
    try:
        tokens_blacklist.insert_one({
            "token": token,
            "fecha": datetime.utcnow()
        })
        return True
    except Exception as e:
        print(f"Error al agregar token a blacklist: {e}")
        return False

def obtener_usuario_por_id(user_id):
    try:
        if not ObjectId.is_valid(user_id):
            return None
        usuario = usuarios_collection.find_one({"_id": ObjectId(user_id)})
        if usuario:
            usuario["_id"] = str(usuario["_id"])
            # No devolver la contraseña
            usuario.pop("password", None)
        return usuario
    except Exception as e:
        print(f"Error al obtener usuario por ID: {e}")
        return None

def actualizar_perfil_usuario(user_id, datos_actualizados):
    try:
        if not ObjectId.is_valid(user_id):
            return {"success": False, "error": "ID de usuario inválido"}
        
        # Campos permitidos para actualizar
        campos_permitidos = ["email", "fullName", "phone", "address"]
        datos = {k: v for k, v in datos_actualizados.items() if k in campos_permitidos}
        
        if not datos:
            return {"success": False, "error": "No hay datos válidos para actualizar"}
        
        resultado = usuarios_collection.update_one(
            {"_id": ObjectId(user_id)}, 
            {"$set": datos}
        )
        
        if resultado.modified_count > 0:
            return {"success": True, "message": "Perfil actualizado exitosamente"}
        else:
            return {"success": False, "error": "No se pudo actualizar el perfil"}
    except Exception as e:
        print(f"Error al actualizar perfil: {e}")
        return {"success": False, "error": "Error interno del servidor"}

def procesar_compra(producto_id, cantidad, comprador_id, datos_compra):
    """
    Procesa una compra y actualiza el stock del producto
    """
    try:
        # Obtener el producto
        producto = obtener_producto_por_id(producto_id)
        if not producto:
            return False, "Producto no encontrado"
        
        # Verificar stock disponible
        if producto['stock'] < cantidad:
            return False, f"Stock insuficiente. Disponible: {producto['stock']}, Solicitado: {cantidad}"
        
        # Verificar que no se compre a sí mismo
        if producto['vendedor'] == comprador_id:
            return False, "No puedes comprar tus propios productos"
        
        # Calcular nuevo stock
        nuevo_stock = producto['stock'] - cantidad
        
        # Actualizar stock del producto
        resultado = productos_collection.update_one(
            {"_id": ObjectId(producto_id)},
            {
                "$set": {
                    "stock": nuevo_stock,
                    "fecha_actualizacion": datetime.utcnow()
                }
            }
        )
        
        if resultado.modified_count == 0:
            return False, "Error al actualizar el stock del producto"
        
        # Crear registro de la compra (opcional - para historial)
        compra_data = {
            "producto_id": producto_id,
            "producto_nombre": producto['nombre'],
            "cantidad": cantidad,
            "precio_unitario": producto['precio'],
            "total": producto['precio'] * cantidad,
            "comprador_id": comprador_id,
            "vendedor_id": producto['vendedor'],
            "datos_compra": datos_compra,
            "fecha_compra": datetime.utcnow(),
            "estado": "completada"
        }
        
        # Aquí podrías guardar en una colección de compras si quieres historial
        # db["Compras"].insert_one(compra_data)
        
        return True, {
            "mensaje": "Compra procesada exitosamente",
            "producto": producto['nombre'],
            "cantidad": cantidad,
            "total": compra_data['total'],
            "nuevo_stock": nuevo_stock
        }
        
    except Exception as e:
        print(f"Error al procesar compra: {e}")
        return False, f"Error al procesar la compra: {str(e)}"