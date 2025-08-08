<template>
  <div class="user-profile">
    <div class="profile-header">
      <button class="btn-back-chat" @click="volverAlChat">← Volver al chat</button>
      <h1>👤 Mi Perfil</h1>
      <p>Gestiona tu información personal</p>
    </div>

    <div class="profile-content">
      <div class="profile-section">
        <h2>📋 Información Personal</h2>
        <form @submit.prevent="updateProfile" class="profile-form">
          <div class="form-grid">
            <div class="form-group">
              <label>👤 Usuario</label>
              <input v-model="profileForm.username" type="text" required />
            </div>

            <div class="form-group">
              <label>📧 Correo Electrónico</label>
              <input v-model="profileForm.email" type="email" required />
            </div>

            <div class="form-group">
              <label>👨‍👩‍👦‍👦 Nombre Completo</label>
              <input v-model="profileForm.fullName" type="text" required />
            </div>

            <div class="form-group">
              <label>📱 Teléfono</label>
              <input v-model="profileForm.phone" type="tel" required />
            </div>

            <div class="form-group full-width">
              <label>📍 Dirección</label>
              <input v-model="profileForm.address" type="text" required />
            </div>

            <div class="form-group full-width">
              <label>📄 Biografía</label>
              <textarea v-model="profileForm.bio" rows="4" placeholder="Cuéntanos sobre ti..."></textarea>
            </div>
          </div>

          <div class="form-actions">
            <button type="submit" class="btn-primary" :disabled="loading">
              {{ loading ? '⏳ Guardando...' : '💾 Guardar Cambios' }}
            </button>
          </div>
        </form>
      </div>

      <div class="profile-section">
        <h2>🔒 Cambiar Contraseña</h2>
        <form @submit.prevent="changePassword" class="password-form">
          <div class="form-group">
            <label>🔒 Contraseña Actual</label>
            <input v-model="passwordForm.currentPassword" type="password" required />
          </div>

          <div class="form-group">
            <label>🆕 Nueva Contraseña</label>
            <input v-model="passwordForm.newPassword" type="password" required />
          </div>

          <div class="form-group">
            <label>✅ Confirmar Nueva Contraseña</label>
            <input v-model="passwordForm.confirmPassword" type="password" required />
          </div>

          <div class="form-actions">
            <button type="submit" class="btn-secondary" :disabled="passwordLoading">
              {{ passwordLoading ? '⏳ Cambiando...' : '🔐 Cambiar Contraseña' }}
            </button>
          </div>
        </form>
      </div>

      <div class="profile-section">
        <h2>📊 Estadísticas de Mi Cuenta</h2>
        <div class="stats-grid">
          <div class="stat-item">
            <div class="stat-number">{{ userStats.productsCount }}</div>
            <div class="stat-label">Productos Publicados</div>
          </div>
          <div class="stat-item">
            <div class="stat-number">{{ userStats.ordersCount }}</div>
            <div class="stat-label">Pedidos Realizados</div>
          </div>
          <div class="stat-item">
            <div class="stat-number">{{ userStats.salesCount }}</div>
            <div class="stat-label">Ventas Completadas</div>
          </div>
          <div class="stat-item">
            <div class="stat-number">{{ userStats.rating }}</div>
            <div class="stat-label">Calificación Promedio</div>
          </div>
        </div>
      </div>

      <div class="profile-section danger-zone">
        <h2>⚠️ Zona de Peligro</h2>
        <div class="danger-actions">
          <div class="danger-item">
            <h3>🗑️ Eliminar Cuenta</h3>
            <p>Esta acción no se puede deshacer. Se eliminarán todos tus datos.</p>
            <button @click="deleteAccount" class="btn-danger">Eliminar Cuenta</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const loading = ref(false)
const passwordLoading = ref(false)

const profileForm = reactive({
  username: '',
  email: '',
  fullName: '',
  phone: '',
  address: '',
  bio: ''
})

const passwordForm = reactive({
  currentPassword: '',
  newPassword: '',
  confirmPassword: ''
})

const userStats = reactive({
  productsCount: 0,
  ordersCount: 0,
  salesCount: 0,
  rating: 0
})

onMounted(() => {
  loadUserProfile()
  loadUserStats()
})

const loadUserProfile = () => {
  const user = localStorage.getItem('user')
  if (user) {
    const userData = JSON.parse(user)
    profileForm.username = userData.username || ''
    profileForm.email = userData.email || ''
    profileForm.fullName = userData.fullName || ''
    profileForm.phone = userData.phone || ''
    profileForm.address = userData.address || ''
    profileForm.bio = userData.bio || ''
  }
}

const loadUserStats = async () => {
  try {
    const token = localStorage.getItem('token')
    const user = JSON.parse(localStorage.getItem('user'))
    
    // Cargar productos del usuario
    const productsResponse = await fetch(`http://localhost:5000/productos/usuario/${user._id}`, {
      headers: { 'Authorization': `Bearer ${token}` }
    })
    const productsData = await productsResponse.json()
    if (productsData.success) {
      userStats.productsCount = productsData.productos.length
    }

    // Simular otras estadísticas (cuando implementes el backend)
    userStats.ordersCount = 12
    userStats.salesCount = 8
    userStats.rating = 4.5
  } catch (error) {
    console.error('Error cargando estadísticas:', error)
  }
}

const updateProfile = async () => {
  loading.value = true
  
  try {
    const token = localStorage.getItem('token')
    const response = await fetch('http://localhost:5000/auth/profile', {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify(profileForm)
    })
    
    const data = await response.json()
    
    if (data.success) {
      // Actualizar datos en localStorage
      const user = JSON.parse(localStorage.getItem('user'))
      const updatedUser = { ...user, ...profileForm }
      localStorage.setItem('user', JSON.stringify(updatedUser))
      
      alert('✅ Perfil actualizado correctamente')
    } else {
      alert('❌ Error al actualizar perfil: ' + data.error)
    }
  } catch (error) {
    alert('❌ Error de conexión')
  } finally {
    loading.value = false
  }
}

const changePassword = async () => {
  if (passwordForm.newPassword !== passwordForm.confirmPassword) {
    alert('❌ Las contraseñas no coinciden')
    return
  }
  
  passwordLoading.value = true
  
  try {
    const token = localStorage.getItem('token')
    const response = await fetch('http://localhost:5000/auth/change-password', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({
        currentPassword: passwordForm.currentPassword,
        newPassword: passwordForm.newPassword
      })
    })
    
    const data = await response.json()
    
    if (data.success) {
      alert('✅ Contraseña cambiada correctamente')
      // Limpiar formulario
      Object.keys(passwordForm).forEach(key => passwordForm[key] = '')
    } else {
      alert('❌ Error al cambiar contraseña: ' + data.error)
    }
  } catch (error) {
    alert('❌ Error de conexión')
  } finally {
    passwordLoading.value = false
  }
}

const deleteAccount = () => {
  if (confirm('⚠️ ¿Estás seguro de que quieres eliminar tu cuenta? Esta acción no se puede deshacer.')) {
    if (confirm('🔴 Esta es tu última advertencia. ¿Realmente quieres eliminar tu cuenta?')) {
      // Implementar eliminación de cuenta
      alert('🗑️ Función de eliminación de cuenta en desarrollo')
    }
  }
}

const volverAlChat = () => {
  router.push('/chat')
}
</script>

<style scoped>
.user-profile {
  padding: 20px;
}

.profile-header {
  margin-bottom: 30px;
}

.profile-header h1 {
  margin: 0 0 10px 0;
  color: #333;
}

.profile-header p {
  color: #666;
  font-size: 1.1rem;
}

.profile-content {
  display: flex;
  flex-direction: column;
  gap: 30px;
}

.profile-section {
  background: white;
  border-radius: 15px;
  padding: 25px;
  box-shadow: 0 4px 15px rgba(0,0,0,0.1);
}

.profile-section h2 {
  margin: 0 0 20px 0;
  color: #333;
}

.form-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.form-group.full-width {
  grid-column: 1 / -1;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.form-group label {
  font-weight: 600;
  color: #333;
}

.form-group input,
.form-group textarea {
  padding: 12px;
  border: 2px solid #e1e5e9;
  border-radius: 8px;
  font-size: 14px;
}

.form-group input:focus,
.form-group textarea:focus {
  outline: none;
  border-color: #667eea;
}

.form-actions {
  margin-top: 20px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 20px;
}

.stat-item {
  text-align: center;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 10px;
}

.stat-number {
  font-size: 2rem;
  font-weight: bold;
  color: #667eea;
  margin-bottom: 5px;
}

.stat-label {
  color: #666;
  font-size: 0.9rem;
}

.danger-zone {
  border: 2px solid #dc3545;
}

.danger-zone h2 {
  color: #dc3545;
}

.danger-item {
  padding: 20px;
  background: #fff5f5;
  border-radius: 10px;
  border: 1px solid #fecaca;
}

.danger-item h3 {
  margin: 0 0 10px 0;
  color: #dc3545;
}

.danger-item p {
  color: #666;
  margin-bottom: 15px;
}

.btn-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  padding: 12px 20px;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
}

.btn-secondary {
  background: #f8f9fa;
  color: #333;
  border: 2px solid #e1e5e9;
  padding: 12px 20px;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
}

.btn-danger {
  background: #dc3545;
  color: white;
  border: none;
  padding: 12px 20px;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
}

.btn-back-chat {
  background: #4a5568;
  color: white;
  border: none;
  border-radius: 8px;
  padding: 10px 16px;
  cursor: pointer;
  font-size: 1rem;
  transition: background 0.3s;
  margin-bottom: 20px;
}

.btn-back-chat:hover {
  background: #2d3748;
}

@media (max-width: 768px) {
  .form-grid {
    grid-template-columns: 1fr;
  }
  
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
