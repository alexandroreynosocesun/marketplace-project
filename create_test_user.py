#!/usr/bin/env python3
"""
Script para crear un usuario de prueba para las pruebas de seguridad
"""

import requests
import json

BASE_URL = "http://localhost:5000"

def create_test_user():
    """Crear usuario de prueba"""
    try:
        user_data = {
            "username": "testuser",
            "password": "Test123!",
            "email": "test@security.com",
            "fullName": "Usuario de Prueba",
            "phone": "123456789",
            "address": "Dirección de Prueba"
        }
        
        response = requests.post(f"{BASE_URL}/auth/register", json=user_data)
        
        if response.status_code == 201:
            data = response.json()
            if data.get('success'):
                print("✅ Usuario de prueba creado exitosamente")
                print(f"Username: {user_data['username']}")
                print(f"Password: {user_data['password']}")
                return True
            else:
                print(f"❌ Error creando usuario: {data.get('error')}")
                return False
        else:
            print(f"❌ Error HTTP: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error de conexión: {e}")
        return False

if __name__ == "__main__":
    print("🔧 Creando usuario de prueba para pruebas de seguridad...")
    create_test_user()
