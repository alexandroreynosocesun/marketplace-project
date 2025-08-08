import { authService } from '../services/auth'

export async function requireAuth(to, from, next) {
    if (!authService.isAuthenticated()) {
        // Si no hay token, redirigir al login
        return next({ name: 'login' })
    }

    try {
        // Validar el token actual
        const result = await authService.validateToken()
        
        if (result.success) {
            // Token válido, permitir acceso
            return next()
        } else {
            // Token inválido, intentar refresh
            const refreshResult = await authService.refreshToken()
            
            if (refreshResult.success) {
                // Refresh exitoso, permitir acceso
                return next()
            } else {
                // No se pudo refrescar, redirigir al login
                authService.clearAuth()
                return next({ name: 'login' })
            }
        }
    } catch (error) {
        console.error('Error en middleware de autenticación:', error)
        authService.clearAuth()
        return next({ name: 'login' })
    }
}

export function redirectIfAuth(to, from, next) {
    if (authService.isAuthenticated()) {
        // Si ya está autenticado, redirigir al chat
        return next({ name: 'chat' })
    }
    return next()
}
