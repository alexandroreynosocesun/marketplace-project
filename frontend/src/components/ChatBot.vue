<template>
  <div class="chatbot-layout">
    <!-- Sidebar lateral -->
    <aside class="chatbot-sidebar">
      <div class="sidebar-header">
        <h2>🛍️ Marketplace</h2>
        <p>Asistente de Productos</p>
        <div class="user-info">
          <span>👤 {{ currentUser?.username }}</span>
          <button @click="logout" class="btn-logout">🚪 Cerrar Sesión</button>
        </div>
      </div>
      
      <div class="sidebar-content">
        <!-- Funciones del usuario -->
        <div class="sidebar-section">
          <h3>👤 Mi Cuenta</h3>
          <div class="sidebar-menu">
            <button @click="showProfile" class="menu-item">
              <span class="menu-icon">👤</span>
              <span>Mi Perfil</span>
            </button>
            <button @click="showOrders" class="menu-item">
              <span class="menu-icon">📋</span>
              <span>Mis Compras</span>
            </button>
            <button @click="showSellProduct" class="menu-item">
              <span class="menu-icon">💰</span>
              <span>Vender Producto</span>
            </button>
          </div>
        </div>

        <!-- Sugerencias de búsqueda -->
        <div class="sidebar-section">
          <h3>💡 Sugerencias</h3>
          <div class="suggestion-chips">
            <button 
              v-for="suggestion in suggestions" 
              :key="suggestion"
              @click="sendSuggestion(suggestion)"
              class="suggestion-chip"
            >
              {{ suggestion }}
            </button>
          </div>
        </div>
        
        <!-- Estadísticas -->
        <div class="sidebar-section">
          <h3>📊 Estadísticas</h3>
          <div class="stats">
            <div class="stat-item">
              <span class="stat-number">{{ totalProducts }}</span>
              <span class="stat-label">Productos</span>
            </div>
            <div class="stat-item">
              <span class="stat-number">{{ totalCategories }}</span>
              <span class="stat-label">Categorías</span>
            </div>
          </div>
        </div>
      </div>
    </aside>

    <!-- Área principal del chat o gestión de productos -->
    <main class="chatbot-main">
      <div v-if="showSell" class="sell-product-view">
        <div class="sell-header">
          <h2>Vender Producto</h2>
          <button class="btn-primary" @click="openAddProduct">+ Agregar producto</button>
        </div>
        <div v-if="userProducts.length === 0" class="empty-state">
          <p>No tienes productos aún.</p>
        </div>
        <div v-else class="products-list">
          <div v-for="product in userProducts" :key="product.id" class="product-card-sell">
            <div class="product-info-sell">
              <h4>{{ product.nombre }}</h4>
              <p class="product-category">{{ product.categoria }}</p>
              <p class="product-price">${{ product.precio }}</p>
              <p class="product-stock">Stock: {{ product.stock }}</p>
            </div>
            <div class="product-actions">
              <button @click="editProduct(product)" class="btn-edit">Editar</button>
              <button @click="deleteProduct(product.id)" class="btn-delete">Eliminar</button>
              <button @click="changeStock(product)" class="btn-stock">Cambiar Stock</button>
            </div>
          </div>
        </div>
        <!-- Formulario modal para agregar/editar producto -->
        <ProductForm
          v-if="showProductForm"
          :product="editingProduct"
          @close="closeProductForm"
          @save="saveProduct"
        />


      </div>
      <div v-else-if="showCompras" class="compras-list">
        <div class="compras-header">
          <button class="btn-back-chat" @click="volverAlChat">← Volver al chat</button>
          <h2>Mis Compras</h2>
        </div>
        <div v-if="compras.length === 0" class="empty-state">
          <p>No tienes compras registradas.</p>
        </div>
        <div v-else class="products-list">
          <div v-for="compra in compras" :key="compra.nombre + compra.fecha" class="product-card">
            <div class="product-info">
              <h3 class="product-name">{{ compra.nombre }}</h3>
              <div class="product-meta">
                <span class="product-estado">Estado: {{ compra.estado }}</span>
                <span class="product-fecha">Fecha: {{ compra.fecha }}</span>
                <span class="product-total">Total: ${{ compra.total }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
      <div v-else-if="showProfileView" class="profile-view">
        <div class="profile-container">
          <div class="profile-header">
            <button class="btn-back-chat" @click="volverAlChat">← Volver al chat</button>
          </div>
          <div class="profile-card">
            <div class="profile-avatar">
              <span>👤</span>
            </div>
            <h2 class="profile-title">Mi Perfil</h2>
            <div class="profile-fields">
              <div class="profile-field">
                <label>Nombre de usuario:</label>
                <span class="profile-value">{{ currentUser?.username || '—' }}</span>
              </div>
              <div class="profile-field">
                <label>Correo electrónico:</label>
                <span class="profile-value">{{ currentUser?.email || '—' }}</span>
              </div>
              <div class="profile-field">
                <label>Nombre completo:</label>
                <span class="profile-value">{{ currentUser?.fullName || '—' }}</span>
              </div>
              <div class="profile-field">
                <label>Teléfono:</label>
                <span class="profile-value">{{ currentUser?.phone || '—' }}</span>
              </div>
              <div class="profile-field">
                <label>Dirección:</label>
                <span class="profile-value">{{ currentUser?.address || '—' }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
      <div v-else class="chat-container">
        <!-- Header del chat -->
        <header class="chat-header">
          <h1>🤖 Asistente de Productos</h1>
          <p>Pregúntame sobre productos, precios, categorías y más</p>
          <div class="test-navigation">
            <router-link to="/" class="test-link">🔙 Volver al Login</router-link>

          </div>
        </header>

        <!-- Historial de mensajes -->
        <div class="chat-history" ref="chatHistory">
          <div 
            v-for="(message, index) in messages" 
            :key="index"
            :class="['message', message.type]"
          >
            <div class="message-avatar">
              {{ message.type === 'user' ? '👤' : '🤖' }}
            </div>
            <div class="message-content">
              <div class="message-text">{{ message.text }}</div>
              
              <!-- Mostrar productos encontrados -->
              <div v-if="message.products && message.products.length > 0" class="products-grid">
                <div 
                  v-for="product in message.products" 
                  :key="product._id"
                  class="product-card"
                >
                  <div class="product-image">
                    <img :src="product.imagen || '/placeholder.jpg'" :alt="product.nombre" />
                  </div>
                  <div class="product-info">
                    <h4>{{ product.nombre }}</h4>
                    <p class="product-price">${{ product.precio }}</p>
                    <p class="product-description">{{ product.descripcion }}</p>
                    <div class="product-meta">
                      <span class="product-category">{{ product.categoria }}</span>
                      <span class="product-stock">Stock: {{ product.stock }}</span>
                    </div>
                    <div class="product-actions">
                      <button 
                        v-if="product.vendedor === currentUser?._id"
                        class="btn-own-product"
                        disabled
                      >
                        🏠 Este producto es tuyo
                      </button>
                      <button 
                        v-else-if="product.stock <= 0"
                        class="btn-out-of-stock"
                        disabled
                      >
                        ❌ Agotado
                      </button>
                      <button 
                        v-else
                        @click="goToPurchase(product)"
                        class="btn-buy"
                      >
                        🛒 Comprar
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
          
          <!-- Indicador de escritura -->
          <div v-if="isTyping" class="message bot">
            <div class="message-avatar">🤖</div>
            <div class="message-content">
              <div class="typing-indicator">
                <span class="dot"></span>
                <span class="dot"></span>
                <span class="dot"></span>
                <span class="typing-text">Buscando productos...</span>
          </div>
        </div>
      </div>
    </div>

        <!-- Input del chat -->
        <div class="chat-input-container">
          <form @submit.prevent="sendMessage" class="chat-input-form">
      <input
        v-model="currentMessage"
        type="text"
              placeholder="Escribe tu pregunta sobre productos..."
              class="chat-input"
              :disabled="isTyping"
            />
            <button 
              type="submit" 
              class="send-button"
              :disabled="!currentMessage.trim() || isTyping"
            >
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <line x1="22" y1="2" x2="11" y2="13"></line>
                <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
              </svg>
      </button>
    </form>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, nextTick, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import ProductForm from './ProductForm.vue'

const router = useRouter()
const messages = ref([
  { 
    type: 'bot', 
    text: '¡Hola! Soy tu asistente de productos. Puedes preguntarme sobre productos, precios, categorías, o buscar algo específico. ¿En qué puedo ayudarte?' 
  }
])

const currentMessage = ref('')
const isTyping = ref(false)
const chatHistory = ref(null)
const totalProducts = ref(0)
const totalCategories = ref(0)
const currentUser = ref(null)

const suggestions = ref([
  'Mostrar todos los productos',
  'Electrónica',
  'Ropa y Accesorios',
  'Hogar y Jardín',
  'Deportes y Aire Libre',
  'Libros y Entretenimiento'
])

// Estado para vender producto
const showSell = ref(false)
const userProducts = ref([])
const showProductForm = ref(false)
const editingProduct = ref(null)

const showCompras = ref(false)
const compras = ref([])

const showProfileView = ref(false)



onMounted(async () => {
  await loadUserData()
  await loadStats()
  
  // Escuchar sugerencias del sidebar
  window.addEventListener('send-suggestion', (event) => {
    if (event.detail && event.detail.message) {
      currentMessage.value = event.detail.message
      sendMessage()
    }
  })
})

const loadUserData = async () => {
  try {
    const token = localStorage.getItem('access_token')
    if (!token) {
      console.error('No hay token de acceso')
      return
    }

    const response = await fetch('http://localhost:5000/auth/profile', {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })

    const data = await response.json()
    if (data.success) {
      currentUser.value = data.user
    }
  } catch (error) {
    console.error('Error cargando datos del usuario:', error)
  }
}

const loadStats = async () => {
  try {
    const token = localStorage.getItem('access_token')
    if (!token) {
      console.error('No hay token de acceso para cargar estadísticas')
      return
    }

    const response = await fetch('http://localhost:5000/productos', {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
    const data = await response.json()
    
    if (data.success) {
      totalProducts.value = data.total || 0
      // Contar categorías únicas
      const categorias = [...new Set(data.productos.map(p => p.categoria).filter(Boolean))]
      totalCategories.value = categorias.length
    }
  } catch (error) {
    console.error('Error cargando estadísticas:', error)
  }
}

const sendMessage = async () => {
  if (!currentMessage.value.trim() || isTyping.value) return
  
  const userMessage = currentMessage.value
  messages.value.push({ type: 'user', text: userMessage })
  currentMessage.value = ''
  
  await nextTick()
  scrollToBottom()
  
  isTyping.value = true
  
  try {
    const token = localStorage.getItem('access_token')
    if (!token) {
      messages.value.push({
        type: 'bot', 
        text: 'Necesitas iniciar sesión para usar el chatbot.' 
      })
      isTyping.value = false
      return
    }

    // Usar el nuevo endpoint de procesamiento de chat
    const response = await fetch('http://localhost:5000/chat/process', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({
        message: userMessage
      })
    })
    
    const data = await response.json()
    
    if (data.success) {
      // Actualizar sugerencias si se proporcionan
      if (data.suggestions && data.suggestions.length > 0) {
        suggestions.value = data.suggestions
        // Emitir evento para actualizar sugerencias en el sidebar
        window.dispatchEvent(new CustomEvent('update-suggestions', {
          detail: { suggestions: data.suggestions }
        }))
      }
      
      messages.value.push({
        type: 'bot', 
        text: data.response,
        products: data.products || []
      })
    } else {
      messages.value.push({
        type: 'bot', 
        text: 'Lo siento, hubo un error al procesar tu mensaje. Por favor, intenta de nuevo.' 
      })
    }
  } catch (error) {
    console.error('Error al procesar mensaje:', error)
    messages.value.push({
      type: 'bot', 
      text: 'Lo siento, hubo un error al procesar tu mensaje. Por favor, intenta de nuevo.' 
    })
  }
  
  isTyping.value = false
  await nextTick()
  scrollToBottom()
}

const sendSuggestion = (suggestion) => {
  if (suggestion === 'Mostrar todos los productos') {
    currentMessage.value = 'mostrar todos los productos'
  } else {
    currentMessage.value = `productos de ${suggestion}`
  }
  sendMessage()
}

// Función para ir a la página de compra
const goToPurchase = (product) => {
  // Guardar el producto en localStorage para la página de compra
  localStorage.setItem('purchase_product', JSON.stringify(product))
  // Navegar a la página de compra
  router.push('/purchase')
}

const scrollToBottom = () => {
  if (chatHistory.value) {
    chatHistory.value.scrollTop = chatHistory.value.scrollHeight
  }
}

// Funciones del sidebar
const logout = () => {
  localStorage.clear() // Limpia todo el localStorage
  router.push({ name: 'login' })
}

const showProfile = () => {
  showProfileView.value = true
  showSell.value = false
  showCompras.value = false
}

const showOrders = async () => {
  try {
    const token = localStorage.getItem('access_token')
    if (!token) {
      console.error('No hay token de acceso')
      return
    }

    // Por ahora mantenemos las compras simuladas
    // En el futuro esto se conectará con una tabla de órdenes/transacciones
    const response = await fetch('http://localhost:5000/productos', {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
    
    const data = await response.json()
    if (data.success && data.productos) {
      // Simular compras basadas en los productos disponibles
      compras.value = data.productos.slice(0, 3).map(p => ({
        nombre: p.nombre,
        estado: 'entregado',
        fecha: new Date().toLocaleDateString('es-ES'),
        total: p.precio
      }))
    }
    
    showCompras.value = true
    showSell.value = false
  } catch (error) {
    console.error('Error cargando compras:', error)
  }
}

const showSellProduct = () => {
  router.push('/mis-productos')
}

const openAddProduct = () => {
  editingProduct.value = null
  showProductForm.value = true
}

const editProduct = (product) => {
  editingProduct.value = { ...product }
  showProductForm.value = true
}

const closeProductForm = () => {
  showProductForm.value = false
  editingProduct.value = null
}

const saveProduct = (product) => {
  if (product.id) {
    // Editar producto existente
    const idx = userProducts.value.findIndex(p => p.id === product.id)
    if (idx !== -1) userProducts.value[idx] = { ...product }
  } else {
    // Agregar nuevo producto
    product.id = Date.now()
    userProducts.value.push({ ...product })
  }
  closeProductForm()
}

const deleteProduct = (id) => {
  userProducts.value = userProducts.value.filter(p => p.id !== id)
}

const changeStock = (product) => {
  const newStock = prompt('Nuevo stock para ' + product.nombre, product.stock)
  if (newStock !== null && !isNaN(Number(newStock))) {
    product.stock = Number(newStock)
  }
}

const volverAlChat = () => {
  showCompras.value = false
  showProfileView.value = false
}
</script>

<!-- Agrega los estilos para la vista de vender producto -->
<style scoped>
.chatbot-layout {
  display: flex;
  height: 100vh;
  width: 100vw;
  background: #2d3748;
  margin: 0;
  padding: 0;
  overflow: hidden;
}

.chatbot-sidebar {
  width: 300px;
  background: #1a202c;
  border-right: 1px solid #4a5568;
  display: flex;
  flex-direction: column;
  box-shadow: 2px 0 10px rgba(0,0,0,0.3);
  height: 100vh;
}

.sidebar-header {
  padding: 20px;
  border-bottom: 1px solid #4a5568;
  background: linear-gradient(135deg, #4a5568 0%, #2d3748 100%);
  color: white;
}

.sidebar-header h2 {
  margin: 0 0 5px 0;
  font-size: 1.5rem;
}

.sidebar-header p {
  margin: 0 0 15px 0;
  opacity: 0.9;
  font-size: 0.9rem;
}

.user-info {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.user-info span {
  font-weight: 600;
}

.btn-logout {
  background: rgba(255,255,255,0.1);
  color: white;
  border: 1px solid rgba(255,255,255,0.2);
  padding: 8px 16px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
  transition: background 0.3s;
}

.btn-logout:hover {
  background: rgba(255,255,255,0.2);
}

.sidebar-content {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  color: white;
  height: calc(100vh - 120px);
}

/* Estilos para la barra de desplazamiento del sidebar */
.sidebar-content::-webkit-scrollbar {
  width: 8px;
}

.sidebar-content::-webkit-scrollbar-track {
  background: #2d3748;
  border-radius: 4px;
}

.sidebar-content::-webkit-scrollbar-thumb {
  background: #4a5568;
  border-radius: 4px;
}

.sidebar-content::-webkit-scrollbar-thumb:hover {
  background: #718096;
}

.sidebar-section {
  margin-bottom: 30px;
}

.sidebar-section h3 {
  margin: 0 0 15px 0;
  color: white;
  font-size: 1.1rem;
}

.sidebar-menu {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.menu-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  background: #2d3748;
  border: 1px solid #4a5568;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.3s;
  font-size: 0.95rem;
  text-align: left;
  width: 100%;
  color: white;
}

.menu-item:hover {
  background: #4a5568;
  border-color: #718096;
}

.menu-icon {
  font-size: 1.1rem;
}

.suggestion-chips {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.suggestion-chip {
  background: #2d3748;
  border: 1px solid #4a5568;
  border-radius: 20px;
  padding: 8px 16px;
  cursor: pointer;
  transition: all 0.3s;
  font-size: 0.9rem;
  text-align: left;
  color: white;
}

.suggestion-chip:hover {
  background: #4a5568;
  border-color: #718096;
}

.stats {
  display: flex;
  gap: 15px;
}

.stat-item {
  text-align: center;
  flex: 1;
}

.stat-number {
  display: block;
  font-size: 1.5rem;
  font-weight: bold;
  color: #63b3ed;
}

.stat-label {
  font-size: 0.8rem;
  color: #a0aec0;
}

.chatbot-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: #2d3748;
  height: 100vh;
  width: calc(100vw - 300px);
}

.chat-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  width: 100%;
  background: #1a202c;
  box-shadow: 0 4px 15px rgba(0,0,0,0.3);
  height: 100vh;
}

.chat-header {
  padding: 20px;
  border-bottom: 1px solid #4a5568;
  text-align: center;
  background: #1a202c;
}

.chat-header h1 {
  margin: 0 0 5px 0;
  color: white;
  font-size: 1.8rem;
}

.chat-header p {
  margin: 0 0 15px 0;
  color: #a0aec0;
}

.test-navigation {
  margin-top: 15px;
}

.test-link {
  color: #63b3ed;
  text-decoration: none;
  padding: 8px 16px;
  background: rgba(99, 179, 237, 0.1);
  border-radius: 20px;
  font-size: 0.9rem;
  transition: background 0.3s;
}

.test-link:hover {
  background: rgba(99, 179, 237, 0.2);
}



.chat-history {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 20px;
  background: #1a202c;
  height: calc(100vh - 200px);
}

/* Estilos para la barra de desplazamiento del chat */
.chat-history::-webkit-scrollbar {
  width: 10px;
}

.chat-history::-webkit-scrollbar-track {
  background: #2d3748;
  border-radius: 5px;
}

.chat-history::-webkit-scrollbar-thumb {
  background: #4a5568;
  border-radius: 5px;
}

.chat-history::-webkit-scrollbar-thumb:hover {
  background: #718096;
}

.message {
  display: flex;
  gap: 15px;
  align-items: flex-start;
}

.message.user {
  flex-direction: row-reverse;
}

.message-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.2rem;
  background: #2d3748;
  flex-shrink: 0;
  color: white;
}

.message-content {
  flex: 1;
  max-width: 70%;
}

.message-text {
  background: #2d3748;
  padding: 12px 16px;
  border-radius: 15px;
  color: white;
  line-height: 1.4;
}

.message.user .message-text {
  background: #4a5568;
  color: white;
}

.products-grid {
  margin-top: 15px;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 15px;
}

.product-card {
  background: #2d3748;
  border: 1px solid #4a5568;
  border-radius: 10px;
  overflow: hidden;
  transition: transform 0.2s;
}

.product-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 15px rgba(0,0,0,0.3);
}

.product-image {
  height: 120px;
  background: #4a5568;
  display: flex;
  align-items: center;
  justify-content: center;
}

.product-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.product-info {
  padding: 15px;
}

.product-info h4 {
  margin: 0 0 8px 0;
  color: white;
  font-size: 1rem;
}

.product-price {
  font-weight: bold;
  color: #63b3ed;
  margin: 0 0 8px 0;
}

.product-description {
  color: #a0aec0;
  font-size: 0.9rem;
  margin: 0 0 10px 0;
  line-height: 1.3;
}

.product-meta {
  display: flex;
  justify-content: space-between;
  font-size: 0.8rem;
}

.product-category {
  background: #4a5568;
  padding: 2px 8px;
  border-radius: 10px;
  color: #a0aec0;
}

.product-stock {
  color: #68d391;
}

.product-actions {
  margin-top: 12px;
  display: flex;
  justify-content: center;
}

.btn-buy {
  background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
  width: 100%;
}

.btn-buy:hover:not(:disabled) {
  background: linear-gradient(135deg, #218838 0%, #1ea085 100%);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(40, 167, 69, 0.3);
}

.btn-buy:disabled {
  background: #6c757d;
  cursor: not-allowed;
  opacity: 0.6;
}

.btn-own-product {
  background: #ffc107;
  color: #333;
  border: none;
  padding: 8px 16px;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 500;
  cursor: not-allowed;
  transition: all 0.3s ease;
  width: 100%;
  opacity: 0.8;
}

.btn-out-of-stock {
  background: #e53e3e;
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 500;
  cursor: not-allowed;
  transition: all 0.3s ease;
  width: 100%;
  opacity: 0.8;
}

.typing-indicator {
  display: flex;
  align-items: center;
  gap: 5px;
}

.dot {
  width: 8px;
  height: 8px;
  background: #63b3ed;
  border-radius: 50%;
  animation: blink 1.4s infinite both;
}

.dot:nth-child(2) { animation-delay: 0.2s; }
.dot:nth-child(3) { animation-delay: 0.4s; }

@keyframes blink {
  0%, 80%, 100% { opacity: 0.3; }
  40% { opacity: 1; }
}

.typing-text {
  color: #a0aec0;
  font-size: 0.9rem;
}

.chat-input-container {
  padding: 20px;
  border-top: 1px solid #4a5568;
  background: #1a202c;
}

.chat-input-form {
  display: flex;
  gap: 10px;
  align-items: center;
}

.chat-input {
  flex: 1;
  border: 1px solid #4a5568;
  border-radius: 25px;
  padding: 12px 20px;
  font-size: 1rem;
  outline: none;
  transition: border-color 0.3s;
  background: #2d3748;
  color: white;
}

.chat-input::placeholder {
  color: #a0aec0;
}

.chat-input:focus {
  border-color: #63b3ed;
}

.chat-input:disabled {
  background: #4a5568;
  cursor: not-allowed;
}

.send-button {
  background: #63b3ed;
  color: white;
  border: none;
  border-radius: 50%;
  width: 45px;
  height: 45px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: background 0.3s;
}

.send-button:hover:not(:disabled) {
  background: #4299e1;
}

.send-button:disabled {
  background: #4a5568;
  cursor: not-allowed;
}

.sell-product-view {
  padding: 40px;
  color: white;
    height: 100vh;
  overflow-y: auto;
  background: #1a202c;
}
.sell-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}
.products-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}
.product-card-sell {
  background: #2d3748;
  border: 1px solid #4a5568;
  border-radius: 12px;
  padding: 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.product-info-sell h4 {
  margin: 0 0 8px 0;
  color: white;
}
.product-category {
  color: #a0aec0;
  font-size: 0.9rem;
}
.product-price {
  color: #63b3ed;
  font-weight: bold;
  margin: 0 0 8px 0;
}
.product-stock {
  color: #68d391;
  font-size: 0.9rem;
}
.product-actions {
  display: flex;
  gap: 10px;
}
.btn-edit {
  background: #63b3ed;
  color: white;
  border: none;
  border-radius: 8px;
  padding: 8px 14px;
  cursor: pointer;
}
.btn-delete {
  background: #e53e3e;
  color: white;
  border: none;
  border-radius: 8px;
  padding: 8px 14px;
  cursor: pointer;
}
.btn-stock {
  background: #4a5568;
  color: white;
  border: none;
  border-radius: 8px;
  padding: 8px 14px;
  cursor: pointer;
}
.empty-state {
  color: #a0aec0;
  text-align: center;
  margin-top: 40px;
}

.compras-list {
  padding: 40px;
  color: white;
  height: 100vh;
  overflow-y: auto;
  background: #1a202c;
}
.compras-list h2 {
  margin-bottom: 30px;
  color: white;
}
.compras-list .products-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}
.compras-list .product-card {
  background: #2d3748;
  border: 1px solid #4a5568;
  border-radius: 12px;
  padding: 20px;
  display: flex;
  align-items: flex-start;
}
.compras-list .product-info {
  flex: 1;
}
.compras-list .product-name {
  color: white;
  margin: 0 0 8px 0;
  font-size: 1.2rem;
  font-weight: 600;
}
.compras-list .product-meta {
  display: flex;
  gap: 30px;
  margin-top: 10px;
  color: #a0aec0;
  font-size: 0.95rem;
}
.compras-list .empty-state {
  color: #a0aec0;
  text-align: center;
  margin-top: 40px;
}

.compras-header {
  display: flex;
  align-items: center;
  gap: 20px;
  margin-bottom: 30px;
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
}

.btn-back-chat:hover {
  background: #2d3748;
}

.profile-view {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
  background: #1a202c;
  padding: 20px;
}

.profile-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 100%;
  max-width: 500px;
}

.profile-header {
  display: flex;
  justify-content: flex-start;
  width: 100%;
  margin-bottom: 20px;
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
}

.btn-back-chat:hover {
  background: #2d3748;
}

.profile-card {
  background: #2d3748;
  border-radius: 16px;
  padding: 40px 32px;
  box-shadow: 0 8px 32px rgba(0,0,0,0.4);
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.profile-avatar {
  width: 90px;
  height: 90px;
  border-radius: 50%;
  background: #4a5568;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 2.5rem;
  margin-bottom: 18px;
}

.profile-title {
  color: white;
  margin-bottom: 24px;
  font-size: 1.5rem;
  font-weight: 600;
}

.profile-fields {
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.profile-field {
  display: flex;
  justify-content: space-between;
  align-items: center;
  color: #a0aec0;
  font-size: 1rem;
}

.profile-field label {
  font-weight: 600;
  color: #63b3ed;
  min-width: 140px;
}

.profile-value {
  color: white;
  font-weight: 500;
}

@media (max-width: 768px) {
  .chatbot-sidebar {
    display: none;
  }
  
  .chatbot-main {
    width: 100vw;
  }
  
  .chat-container {
    margin: 0;
    border-radius: 0;
  }
  
  .products-grid {
    grid-template-columns: 1fr;
  }
}


</style>