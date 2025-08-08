#!/usr/bin/env python3
"""
Script de demostración de medidas de seguridad
Muestra ejemplos de cómo las protecciones están funcionando
"""

import requests
import json

BASE_URL = "http://localhost:5000"

def demo_security_measures():
    """Demostrar las medidas de seguridad implementadas"""
    print("🔒 DEMOSTRACIÓN DE MEDIDAS DE SEGURIDAD")
    print("=" * 50)
    
    # Crear sesión
    session = requests.Session()
    
    # Login
    print("\n1️⃣  Iniciando sesión...")
    login_response = session.post(f"{BASE_URL}/auth/login", json={
        "username": "testuser",
        "password": "Test123!"
    })
    
    if login_response.status_code == 200:
        data = login_response.json()
        if data.get('success'):
            access_token = data['access_token']
            print("✅ Login exitoso")
            
            headers = {
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json"
            }
            
            # Demo 1: XSS en creación de productos
            print("\n2️⃣  Probando XSS en creación de productos...")
            xss_payloads = [
                "<script>alert('XSS')</script>",
                "<img src=x onerror=alert('XSS')>",
                "javascript:alert('XSS')"
            ]
            
            for i, payload in enumerate(xss_payloads, 1):
                product_data = {
                    "nombre": f"Producto Test {i}",
                    "precio": 100,
                    "descripcion": payload,
                    "categoria": "Test",
                    "stock": 10
                }
                
                response = session.post(f"{BASE_URL}/productos", headers=headers, json=product_data)
                
                if response.status_code == 201:
                    print(f"❌ XSS {i}: Permitido - {payload[:30]}...")
                else:
                    print(f"✅ XSS {i}: Bloqueado - {payload[:30]}...")
            
            # Demo 2: SQL Injection en búsqueda
            print("\n3️⃣  Probando SQL Injection en búsqueda...")
            sql_payloads = [
                "'; DROP TABLE productos; --",
                "' OR 1=1 --",
                "admin'--"
            ]
            
            for i, payload in enumerate(sql_payloads, 1):
                response = session.get(f"{BASE_URL}/productos/buscar?q={payload}", headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get('productos') and len(data['productos']) > 0:
                        print(f"❌ SQL {i}: Posible vulnerabilidad - {payload[:30]}...")
                    else:
                        print(f"✅ SQL {i}: Bloqueado - {payload[:30]}...")
                else:
                    print(f"✅ SQL {i}: Bloqueado (HTTP {response.status_code}) - {payload[:30]}...")
            
            # Demo 3: Validación de entrada
            print("\n4️⃣  Probando validación de entrada...")
            invalid_inputs = [
                {"nombre": "", "precio": 100, "desc": "Campo vacío"},
                {"nombre": "A" * 1000, "precio": 100, "desc": "Longitud excedida"},
                {"nombre": "Producto", "precio": -10, "desc": "Precio negativo"},
                {"nombre": "Producto", "precio": "abc", "desc": "Precio inválido"}
            ]
            
            for i, test_case in enumerate(invalid_inputs, 1):
                product_data = {
                    "nombre": test_case["nombre"],
                    "precio": test_case["precio"],
                    "descripcion": test_case["desc"],
                    "categoria": "Test",
                    "stock": 10
                }
                
                response = session.post(f"{BASE_URL}/productos", headers=headers, json=product_data)
                
                if response.status_code == 400:
                    print(f"✅ Validación {i}: Correcta - {test_case['desc']}")
                else:
                    print(f"❌ Validación {i}: Falló - {test_case['desc']}")
            
            # Demo 4: Crear producto válido
            print("\n5️⃣  Creando producto válido...")
            valid_product = {
                "nombre": "Producto Seguro",
                "precio": 99.99,
                "descripcion": "Este es un producto de prueba seguro",
                "categoria": "Electrónica",
                "stock": 5
            }
            
            response = session.post(f"{BASE_URL}/productos", headers=headers, json=valid_product)
            
            if response.status_code == 201:
                data = response.json()
                print(f"✅ Producto creado exitosamente: {data.get('producto_id')}")
            else:
                print(f"❌ Error creando producto: {response.status_code}")
            
            # Demo 5: Búsqueda válida
            print("\n6️⃣  Probando búsqueda válida...")
            valid_searches = ["laptop", "phone", "camera"]
            
            for search_term in valid_searches:
                response = session.get(f"{BASE_URL}/productos/buscar?q={search_term}", headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    print(f"✅ Búsqueda '{search_term}': {len(data.get('productos', []))} resultados")
                else:
                    print(f"❌ Error en búsqueda '{search_term}': {response.status_code}")
        
        else:
            print("❌ Login fallido")
    else:
        print("❌ Error de conexión")

if __name__ == "__main__":
    demo_security_measures()

