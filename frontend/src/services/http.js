import { authService } from './auth'

class HttpService {
    async fetch(url, options = {}) {
        try {
            // Si la ruta no es de autenticación, agregar token
            if (!url.includes('/auth/login') && !url.includes('/auth/register')) {
                const headers = options.headers || {}
                options.headers = {
                    ...headers,
                    ...authService.getAuthHeaders()
                }
            }

            const response = await fetch(url, options)
            const data = await response.json()

            // Si hay error de token, intentar refrescarlo
            if (response.status === 401 && data.error === 'Token expirado') {
                const refreshResult = await authService.refreshToken()
                
                if (refreshResult.success) {
                    // Reintentar la petición original con el nuevo token
                    options.headers = {
                        ...options.headers,
                        'Authorization': `Bearer ${localStorage.getItem('access_token')}`
                    }
                    return this.fetch(url, options)
                } else {
                    // No se pudo refrescar, limpiar auth
                    authService.clearAuth()
                    throw new Error('Sesión expirada')
                }
            }

            return data
        } catch (error) {
            console.error('Error en petición HTTP:', error)
            throw error
        }
    }

    // Métodos helper para diferentes tipos de peticiones
    async get(url) {
        return this.fetch(url)
    }

    async post(url, data) {
        return this.fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        })
    }

    async put(url, data) {
        return this.fetch(url, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        })
    }

    async delete(url) {
        return this.fetch(url, {
            method: 'DELETE'
        })
    }
}

export const httpService = new HttpService()
