const API_URL = 'http://localhost:5000'

class AuthService {
    // Función para registrar un nuevo usuario
    async register(userData) {
        try {
            const response = await fetch(`${API_URL}/auth/register`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(userData)
            })
            return await response.json()
        } catch (error) {
            console.error('Error en registro:', error)
            return {
                success: false,
                error: 'Error de conexión con el servidor'
            }
        }
    }

    // Función para iniciar sesión
    async login(username, password) {
        try {
            const response = await fetch(`${API_URL}/auth/login`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ username, password })
            })
            const data = await response.json()
            
            if (data.success) {
                this.setTokens(data.access_token, data.refresh_token)
                this.setUser(data.user)
            }
            
            return data
        } catch (error) {
            console.error('Error en login:', error)
            return {
                success: false,
                error: 'Error de conexión con el servidor'
            }
        }
    }

    // Función para cerrar sesión
    async logout() {
        try {
            const response = await fetch(`${API_URL}/auth/logout`, {
                method: 'POST',
                headers: this.getAuthHeaders()
            })
            
            // Limpiar localStorage independientemente de la respuesta
            this.clearAuth()
            
            return await response.json()
        } catch (error) {
            console.error('Error en logout:', error)
            // Limpiar localStorage incluso si hay error
            this.clearAuth()
            return {
                success: true,
                message: 'Sesión cerrada localmente'
            }
        }
    }

    // Función para refrescar el token
    async refreshToken() {
        try {
            const refresh_token = localStorage.getItem('refresh_token')
            if (!refresh_token) {
                throw new Error('No hay refresh token disponible')
            }

            const response = await fetch(`${API_URL}/auth/refresh`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ refresh_token })
            })
            
            const data = await response.json()
            
            if (data.success) {
                this.setTokens(data.access_token, refresh_token)
                return data
            } else {
                this.clearAuth()
                throw new Error(data.error)
            }
        } catch (error) {
            console.error('Error al refrescar token:', error)
            this.clearAuth()
            return {
                success: false,
                error: 'Error al refrescar la sesión'
            }
        }
    }

    // Función para validar el token actual
    async validateToken() {
        try {
            const response = await fetch(`${API_URL}/auth/validate`, {
                headers: this.getAuthHeaders()
            })
            
            const data = await response.json()
            
            if (!data.success) {
                // Si el token no es válido, intentar refrescarlo
                return await this.refreshToken()
            }
            
            return data
        } catch (error) {
            console.error('Error al validar token:', error)
            return {
                success: false,
                error: 'Error al validar la sesión'
            }
        }
    }

    // Función para obtener el perfil del usuario
    async getProfile() {
        try {
            const response = await fetch(`${API_URL}/auth/profile`, {
                headers: this.getAuthHeaders()
            })
            
            const data = await response.json()
            
            if (data.success) {
                this.setUser(data.user)
            }
            
            return data
        } catch (error) {
            console.error('Error al obtener perfil:', error)
            return {
                success: false,
                error: 'Error al obtener el perfil'
            }
        }
    }

    // Función para actualizar el perfil
    async updateProfile(userData) {
        try {
            const response = await fetch(`${API_URL}/auth/profile`, {
                method: 'PUT',
                headers: this.getAuthHeaders(),
                body: JSON.stringify(userData)
            })
            
            const data = await response.json()
            
            if (data.success) {
                this.setUser({ ...this.getUser(), ...userData })
            }
            
            return data
        } catch (error) {
            console.error('Error al actualizar perfil:', error)
            return {
                success: false,
                error: 'Error al actualizar el perfil'
            }
        }
    }

    // Funciones auxiliares
    setTokens(access_token, refresh_token) {
        localStorage.setItem('access_token', access_token)
        if (refresh_token) {
            localStorage.setItem('refresh_token', refresh_token)
        }
    }

    setUser(user) {
        localStorage.setItem('user', JSON.stringify(user))
    }

    getUser() {
        const user = localStorage.getItem('user')
        return user ? JSON.parse(user) : null
    }

    getAuthHeaders() {
        const access_token = localStorage.getItem('access_token')
        return {
            'Authorization': `Bearer ${access_token}`,
            'Content-Type': 'application/json'
        }
    }

    clearAuth() {
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
        localStorage.removeItem('user')
    }

    isAuthenticated() {
        return !!localStorage.getItem('access_token')
    }
}

export const authService = new AuthService()
