import re
import html
from typing import Any, Dict, List, Union
from bson import ObjectId

class SecurityValidator:
    """Clase para validar y sanitizar datos de entrada"""
    
    # Patrones peligrosos para SQL Injection (aunque usamos MongoDB, es buena práctica)
    SQL_INJECTION_PATTERNS = [
        r"(\b(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|EXEC|UNION|SCRIPT)\b)",
        r"(\b(OR|AND)\b\s+\d+\s*=\s*\d+)",
        r"(\b(OR|AND)\b\s+['\"]?\w+['\"]?\s*=\s*['\"]?\w+['\"]?)",
        r"(--|#|/\*|\*/)",
        r"(\b(WAITFOR|DELAY)\b)",
        r"(\b(CHAR|ASCII|CONVERT|CAST)\b)",
        r"(\b(INFORMATION_SCHEMA|SYSOBJECTS|SYSCOLUMNS)\b)",
    ]
    
    # Patrones peligrosos para XSS
    XSS_PATTERNS = [
        r"<script[^>]*>.*?</script>",
        r"<iframe[^>]*>.*?</iframe>",
        r"<object[^>]*>.*?</object>",
        r"<embed[^>]*>.*?</embed>",
        r"<form[^>]*>.*?</form>",
        r"<input[^>]*>",
        r"<textarea[^>]*>.*?</textarea>",
        r"<select[^>]*>.*?</select>",
        r"<button[^>]*>.*?</button>",
        r"<link[^>]*>",
        r"<meta[^>]*>",
        r"<style[^>]*>.*?</style>",
        r"<link[^>]*>",
        r"javascript:",
        r"vbscript:",
        r"data:",
        r"on\w+\s*=",
        r"<.*?on\w+\s*=",
    ]
    
    # Caracteres peligrosos
    DANGEROUS_CHARS = ['<', '>', '"', "'", '&', ';', '(', ')', '{', '}', '[', ']']
    
    @classmethod
    def sanitize_string(cls, value: str, max_length: int = 500) -> str:
        """Sanitiza una cadena de texto contra XSS"""
        if not isinstance(value, str):
            return str(value)
        
        # Limitar longitud
        if len(value) > max_length:
            value = value[:max_length]
        
        # Verificar si contiene patrones XSS antes de sanitizar
        for pattern in cls.XSS_PATTERNS:
            if re.search(pattern, value, re.IGNORECASE | re.DOTALL):
                # Si contiene XSS, rechazar completamente
                return ""
        
        # Escapar caracteres HTML
        value = html.escape(value)
        
        # Remover caracteres peligrosos adicionales
        for char in cls.DANGEROUS_CHARS:
            value = value.replace(char, '')
        
        return value.strip()
    
    @classmethod
    def validate_email(cls, email: str) -> bool:
        """Valida formato de email de forma segura"""
        if not isinstance(email, str):
            return False
        
        # Patrón básico de email
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @classmethod
    def validate_username(cls, username: str) -> bool:
        """Valida username de forma segura"""
        if not isinstance(username, str):
            return False
        
        # Solo letras, números, guiones bajos, longitud 3-20
        pattern = r'^[a-zA-Z0-9_]{3,20}$'
        return bool(re.match(pattern, username))
    
    @classmethod
    def validate_object_id(cls, object_id: str) -> bool:
        """Valida si es un ObjectId válido de MongoDB"""
        try:
            return ObjectId.is_valid(object_id)
        except:
            return False
    
    @classmethod
    def sanitize_product_data(cls, data: Dict[str, Any]) -> Dict[str, Any]:
        """Sanitiza datos de producto"""
        sanitized = {}
        
        # Campos de texto
        text_fields = ['nombre', 'descripcion', 'categoria', 'imagen']
        for field in text_fields:
            if field in data and data[field]:
                sanitized[field] = cls.sanitize_string(str(data[field]))
        
        # Campos numéricos
        numeric_fields = ['precio', 'stock']
        for field in numeric_fields:
            if field in data:
                try:
                    sanitized[field] = float(data[field]) if field == 'precio' else int(data[field])
                except (ValueError, TypeError):
                    sanitized[field] = 0
        
        # Campo vendedor (debe ser ObjectId válido)
        if 'vendedor' in data and data['vendedor']:
            if cls.validate_object_id(str(data['vendedor'])):
                sanitized['vendedor'] = str(data['vendedor'])
        
        return sanitized
    
    @classmethod
    def sanitize_user_data(cls, data: Dict[str, Any]) -> Dict[str, Any]:
        """Sanitiza datos de usuario"""
        sanitized = {}
        
        # Campos de texto
        text_fields = ['username', 'email', 'fullName', 'phone', 'address']
        for field in text_fields:
            if field in data and data[field]:
                if field == 'email':
                    if cls.validate_email(str(data[field])):
                        sanitized[field] = str(data[field]).lower()
                elif field == 'username':
                    if cls.validate_username(str(data[field])):
                        sanitized[field] = str(data[field])
                else:
                    sanitized[field] = cls.sanitize_string(str(data[field]))
        
        return sanitized
    
    @classmethod
    def validate_search_query(cls, query: str) -> bool:
        """Valida consulta de búsqueda"""
        if not isinstance(query, str):
            return False
        
        # Verificar longitud mínima y máxima
        if len(query) < 2 or len(query) > 100:
            return False
        
        # Verificar patrones peligrosos
        for pattern in cls.SQL_INJECTION_PATTERNS:
            if re.search(pattern, query, re.IGNORECASE):
                return False
        
        # Verificar caracteres peligrosos
        dangerous_chars = ["'", '"', ';', '--', '/*', '*/', '=', '>', '<', '(', ')', '{', '}']
        for char in dangerous_chars:
            if char in query:
                return False
        
        return True
    
    @classmethod
    def sanitize_search_query(cls, query: str) -> str:
        """Sanitiza consulta de búsqueda"""
        if not cls.validate_search_query(query):
            return ""
        
        # Sanitizar y limitar longitud
        sanitized = cls.sanitize_string(query, max_length=100)
        return sanitized

# Función de utilidad para logging de seguridad
def log_security_event(event_type: str, details: str, user_id: str = None):
    """Registra eventos de seguridad"""
    import logging
    from datetime import datetime
    
    logger = logging.getLogger('security')
    logger.setLevel(logging.INFO)
    
    # Crear handler si no existe
    if not logger.handlers:
        handler = logging.FileHandler('security.log')
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    
    log_message = f"SECURITY_EVENT: {event_type} - {details}"
    if user_id:
        log_message += f" - User: {user_id}"
    
    logger.warning(log_message)
