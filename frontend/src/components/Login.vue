<template>
  <div class="login-container">
    <div class="login-card">
      <div class="login-header">
        <h1>🛍️ Marketplace</h1>
        <p>{{ isLogin ? 'Inicia sesión' : 'Crea tu cuenta' }}</p>
      </div>

      <form @submit.prevent="handleSubmit" class="login-form">
        <div class="form-group">
          <label>👤 Usuario</label>
          <input 
            v-model="form.username" 
            type="text" 
            required 
            placeholder="Ingresa tu usuario"
          />
        </div>

        <div class="form-group">
          <label>🔒 Contraseña</label>
          <input 
            v-model="form.password" 
            type="password" 
            required 
            placeholder="Ingresa tu contraseña"
          />
        </div>

        <div v-if="!isLogin" class="form-group">
          <label>📧 Correo Electrónico</label>
          <input 
            v-model="form.email" 
            type="email" 
            required 
            placeholder="Ingresa tu correo electrónico"
          />
        </div>

        <div v-if="!isLogin" class="form-group">
          <label>👨‍👩‍👦‍👦 Nombre Completo</label>
          <input 
            v-model="form.fullName" 
            type="text" 
            required 
            placeholder="Nombre y apellido"
          />
        </div>

        <div v-if="!isLogin" class="form-group">
          <label>📱 Teléfono</label>
          <input 
            v-model="form.phone" 
            type="tel" 
            required
            placeholder="Ingresa tu teléfono"
          />
        </div>

        <div v-if="!isLogin" class="form-group">
          <label>📍 Dirección</label>
          <input 
            v-model="form.address" 
            type="text" 
            required
            placeholder="Ingresa tu dirección completa"
          />
        </div>

        <div class="form-actions">
          <button type="submit" class="btn-primary" :disabled="loading">
            {{ loading ? '⏳ Cargando...' : (isLogin ? '🚀 Iniciar Sesión' : '✅ Crear Cuenta') }}
          </button>
        </div>
        
        <div v-if="error" class="error-message">
          ❌ {{ error }}
        </div>

        <div v-if="successMessage" class="success-message">
          ✅ {{ successMessage }}
        </div>
      </form>

      <div class="login-footer">
        <button @click="toggleMode" class="btn-link">
          {{ isLogin ? '¿No tienes cuenta? Regístrate' : '¿Ya tienes cuenta? Inicia sesión' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

const isLogin = ref(true)
const loading = ref(false)
const error = ref('')
const successMessage = ref('')

const form = reactive({
  username: '',
  password: '',
  email: '',
  fullName: '',
  phone: '',
  address: ''
})

// Función eliminada para evitar duplicación

const toggleMode = () => {
  isLogin.value = !isLogin.value
  error.value = ''
  successMessage.value = ''
  // Limpiar formulario
  Object.keys(form).forEach(key => form[key] = '')
}

const validatePassword = (password) => {
  if (password.length < 8) {
    return 'La contraseña debe tener al menos 8 caracteres'
  }
  if (!/[A-Z]/.test(password)) {
    return 'La contraseña debe contener al menos una mayúscula'
  }
  if (!/[a-z]/.test(password)) {
    return 'La contraseña debe contener al menos una minúscula'
  }
  if (!/\d/.test(password)) {
    return 'La contraseña debe contener al menos un número'
  }
  return ''
}

const validateEmail = (email) => {
  const pattern = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/
  return pattern.test(email)
}

const handleSubmit = async () => {
  loading.value = true
  error.value = ''
  successMessage.value = ''

  try {
    if (isLogin.value) {
      // Validar campos de login
      if (!form.username || !form.password) {
        error.value = 'Por favor completa todos los campos'
        return
      }
    } else {
      // Validar campos de registro
      if (!form.username || !form.password || !form.email || !form.fullName || !form.phone || !form.address) {
        error.value = 'Por favor completa todos los campos'
        return
      }

      // Validar contraseña
      const passwordError = validatePassword(form.password)
      if (passwordError) {
        error.value = passwordError
        return
      }

      // Validar email
      if (!validateEmail(form.email)) {
        error.value = 'Por favor ingresa un email válido'
        return
      }
    }

    if (isLogin.value) {
      // Lógica de inicio de sesión
      try {
        console.log('Intentando iniciar sesión...')
        const response = await fetch('http://localhost:5000/auth/login', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            username: form.username,
            password: form.password
          })
        })

        console.log('Respuesta recibida:', response.status)
        const data = await response.json()
        console.log('Datos recibidos:', data)

        if (data.success) {
          console.log('Login exitoso')
          localStorage.setItem('access_token', data.access_token)
          localStorage.setItem('refresh_token', data.refresh_token)
          localStorage.setItem('user', JSON.stringify(data.user))
          console.log('Redirigiendo a chat...')
          await router.push({ name: 'chat' })
          console.log('Redirección completada')
        } else {
          console.log('Error en login:', data.error)
          error.value = data.error || 'Error al iniciar sesión'
        }
      } catch (err) {
        console.error('Error en la petición:', err)
        error.value = 'Error de conexión con el servidor'
      }
    } else {
      // Lógica de registro
      const response = await fetch('http://localhost:5000/auth/register', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          username: form.username,
          password: form.password,
          email: form.email,
          fullName: form.fullName,
          phone: form.phone,
          address: form.address
        })
      })

      const data = await response.json()

      if (data.success) {
        successMessage.value = data.message
        // Limpiar formulario
        Object.keys(form).forEach(key => form[key] = '')
        
        // Regresar al login después de 2 segundos
        setTimeout(() => {
          isLogin.value = true
          successMessage.value = ''
        }, 2000)
      } else {
        error.value = data.error
      }
    }
  } catch (err) {
    error.value = 'Error de conexión con el servidor'
    console.error('Error:', err)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  height: 100vh;
  width: 100vw;
  background: #000000;
  padding: 0;
  margin: 0;
}

.login-card {
  background: #1a202c;
  border-radius: 20px;
  padding: 30px;
  box-shadow: 0 20px 40px rgba(0,0,0,0.5);
  width: 100%;
  max-width: 380px;
  border: none;
}

.login-header {
  text-align: center;
  margin-bottom: 25px;
}

.login-header h1 {
  font-size: 2.2rem;
  margin-bottom: 8px;
  color: white;
}

.login-header p {
  color: #a0aec0;
  font-size: 1rem;
}

.login-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.form-group label {
  font-weight: 600;
  color: white;
  font-size: 0.9rem;
}

.form-group input {
  padding: 10px 14px;
  border: 2px solid #4a5568;
  border-radius: 8px;
  font-size: 14px;
  transition: border-color 0.3s;
  background: #2d3748;
  color: white;
}

.form-group input::placeholder {
  color: #a0aec0;
}

.form-group input:focus {
  outline: none;
  border-color: #63b3ed;
}

.btn-primary {
  background: #63b3ed;
  color: white;
  border: none;
  padding: 12px 18px;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: transform 0.2s;
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  background: #4299e1;
}

.btn-primary:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.btn-secondary {
  background: #4a5568;
  color: white;
  border: none;
  padding: 12px 18px;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: transform 0.2s;
}

.btn-secondary:hover:not(:disabled) {
  transform: translateY(-2px);
  background: #3a475a;
}

.btn-secondary:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.btn-test {
  background: #4299e1;
  color: white;
  border: none;
  padding: 12px 18px;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: transform 0.2s;
}

.btn-test:hover:not(:disabled) {
  transform: translateY(-2px);
  background: #3182ce;
}

.btn-test:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.test-actions {
  margin-top: 20px;
  text-align: center;
}

.btn-link {
  background: none;
  border: none;
  color: #63b3ed;
  cursor: pointer;
  text-decoration: underline;
  font-size: 13px;
}

.btn-link:hover {
  color: #4299e1;
}

.error-message {
  background: #742a2a;
  color: #feb2b2;
  padding: 10px;
  border-radius: 6px;
  text-align: center;
  font-size: 13px;
  border: 1px solid #c53030;
}

.success-message {
  background: #22543d;
  color: #9ae6b4;
  padding: 10px;
  border-radius: 6px;
  text-align: center;
  font-size: 13px;
  border: 1px solid #38a169;
}

.login-footer {
  text-align: center;
  margin-top: 18px;
  padding-top: 18px;
  border-top: 1px solid #4a5568;
}
</style>
