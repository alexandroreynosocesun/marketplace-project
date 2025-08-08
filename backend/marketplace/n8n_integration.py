import os
import requests
import json
from datetime import datetime, timezone
from typing import Dict, Any, Optional

class N8nIntegration:
    """
    Clase para manejar la integración con n8n
    """
    
    def __init__(self, n8n_url: str = None):
        # Permitir override por variable de entorno y usar el host interno de Docker por defecto
        self.n8n_url = n8n_url or os.getenv("N8N_URL", "http://n8n:5678")
        self.webhook_path = "/webhook/chatbot"
        
    def send_to_n8n(self, message: str, user_id: str, username: str, user_token: Optional[str] = None) -> Dict[str, Any]:
        """
        Envía un mensaje al webhook de n8n para procesamiento
        """
        try:
            payload = {
                "message": message,
                "user_id": user_id,
                "username": username,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "session_id": f"session_{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            }
            if user_token:
                payload["user_token"] = user_token
            
            response = requests.post(
                f"{self.n8n_url}{self.webhook_path}",
                json=payload,
                timeout=30,
                headers={
                    "Content-Type": "application/json",
                    "User-Agent": "Marketplace-Chatbot/1.0"
                }
            )
            
            if response.status_code == 200:
                return {
                    "success": True,
                    "data": response.json(),
                    "source": "n8n"
                }
            else:
                return {
                    "success": False,
                    "error": f"n8n responded with status {response.status_code}",
                    "source": "n8n"
                }
                
        except requests.exceptions.Timeout:
            return {
                "success": False,
                "error": "n8n timeout - service not responding",
                "source": "n8n"
            }
        except requests.exceptions.ConnectionError:
            return {
                "success": False,
                "error": "n8n connection error - service not available",
                "source": "n8n"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "source": "n8n"
            }
    
    def test_connection(self) -> bool:
        """
        Prueba la conexión con n8n
        """
        try:
            response = requests.get(f"{self.n8n_url}/health", timeout=5)
            return response.status_code == 200
        except:
            return False

def process_with_n8n_fallback(message: str, user_id: str, username: str, fallback_function, user_token: Optional[str] = None):
    """
    Procesa un mensaje usando n8n con fallback a procesamiento local
    """
    n8n = N8nIntegration()
    
    # Intentar con n8n primero
    n8n_result = n8n.send_to_n8n(message, user_id, username, user_token)
    
    if n8n_result["success"]:
        print("✅ Procesado con n8n exitosamente")
        return n8n_result["data"]
    else:
        print(f"⚠️ n8n no disponible: {n8n_result['error']}")
        print("🔄 Usando procesamiento local como fallback")
        return fallback_function(message, user_id, username)

# Ejemplo de uso
if __name__ == "__main__":
    # Función de fallback (procesamiento local)
    def local_processing(message, user_id, username):
        return {
            "response": f"Procesamiento local: {message}",
            "products": [],
            "suggestions": ["Mostrar todos los productos", "Electrónica"],
            "intent": "local_fallback"
        }
    
    # Probar la integración
    test_message = "Hola, quiero ver productos de electrónica"
    result = process_with_n8n_fallback(
        test_message, 
        "user123", 
        "testuser", 
        local_processing
    )
    
    print("Resultado:", json.dumps(result, indent=2, ensure_ascii=False))
