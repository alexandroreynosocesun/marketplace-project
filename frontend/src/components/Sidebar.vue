<template>
  <aside class="sidebar">
    <nav class="sidebar-nav">
      <div class="nav-section">
        <h3>🏠 Navegación</h3>
        <ul class="nav-list">
          <li>
            <router-link 
              to="/dashboard"
              class="nav-item"
              active-class="active"
            >
              📊 Dashboard
            </router-link>
          </li>
          <li>
            <router-link 
              to="/search"
              class="nav-item"
              active-class="active"
            >
              🔍 Buscar Productos
            </router-link>
          </li>
        </ul>
      </div>

      <div class="nav-section">
        <h3>📦 Mis Productos</h3>
        <ul class="nav-list">
          <li>
            <router-link 
              to="/my-products"
              class="nav-item"
              active-class="active"
            >
              📦 Gestionar Productos
            </router-link>
          </li>
        </ul>
      </div>

      <div class="nav-section">
        <h3>💬 Comunicación</h3>
        <ul class="nav-list">
          <li>
            <router-link 
              to="/chat"
              class="nav-item"
              active-class="active"
            >
              🤖 ChatBot
            </router-link>
          </li>
        </ul>
      </div>

      <div class="nav-section" v-if="suggestions.length > 0">
        <h3>💡 Sugerencias</h3>
        <ul class="nav-list">
          <li v-for="suggestion in suggestions" :key="suggestion">
            <button 
              @click="handleSuggestion(suggestion)"
              class="suggestion-item"
            >
              {{ suggestion }}
            </button>
          </li>
        </ul>
      </div>

      <div class="nav-section">
        <h3>⚙️ Configuración</h3>
        <ul class="nav-list">
          <li>
            <router-link 
              to="/profile"
              class="nav-item"
              active-class="active"
            >
              👤 Mi Perfil
            </router-link>
          </li>
          <li>
            <router-link 
              to="/orders"
              class="nav-item"
              active-class="active"
            >
              📋 Mis Pedidos
            </router-link>
          </li>
        </ul>
      </div>
    </nav>
  </aside>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const suggestions = ref([])

// Sugerencias por defecto
const defaultSuggestions = [
  'Mostrar todos los productos',
  'Electrónica',
  'Ropa y Accesorios',
  'Hogar y Jardín',
  'Deportes y Aire Libre',
  'Libros y Entretenimiento'
]

onMounted(() => {
  // Cargar sugerencias por defecto
  suggestions.value = defaultSuggestions
  
  // Intentar obtener sugerencias del localStorage (si vienen del chatbot)
  const savedSuggestions = localStorage.getItem('chatbot_suggestions')
  if (savedSuggestions) {
    try {
      const parsed = JSON.parse(savedSuggestions)
      if (Array.isArray(parsed) && parsed.length > 0) {
        suggestions.value = parsed
      }
    } catch (e) {
      console.log('Error parsing suggestions:', e)
    }
  }
})

const handleSuggestion = (suggestion) => {
  // Navegar al chat y enviar la sugerencia
  router.push('/chat')
  
  // Emitir evento para que el chatbot procese la sugerencia
  setTimeout(() => {
    window.dispatchEvent(new CustomEvent('send-suggestion', {
      detail: { message: suggestion }
    }))
  }, 100)
}

// Escuchar actualizaciones de sugerencias desde el chatbot
window.addEventListener('update-suggestions', (event) => {
  if (event.detail && Array.isArray(event.detail.suggestions)) {
    suggestions.value = event.detail.suggestions
    localStorage.setItem('chatbot_suggestions', JSON.stringify(event.detail.suggestions))
  }
})
</script>

<style scoped>
.sidebar {
  width: 280px;
  background: white;
  border-right: 1px solid #e1e5e9;
  padding: 20px 0;
  box-shadow: 2px 0 10px rgba(0,0,0,0.1);
  height: calc(100vh - 80px);
  overflow-y: auto;
}

.sidebar-nav {
  padding: 0 20px;
}

.nav-section {
  margin-bottom: 30px;
}

.nav-section h3 {
  color: #333;
  font-size: 1rem;
  font-weight: 600;
  margin-bottom: 15px;
  padding-bottom: 8px;
  border-bottom: 2px solid #f0f0f0;
}

.nav-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.nav-list li {
  margin-bottom: 8px;
}

.nav-item {
  width: 100%;
  text-align: left;
  background: none;
  border: none;
  padding: 12px 16px;
  border-radius: 10px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  color: #666;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  gap: 10px;
  text-decoration: none;
}

.nav-item:hover {
  background: #f8f9fa;
  color: #667eea;
  transform: translateX(5px);
}

.nav-item.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
}

.nav-item.active:hover {
  transform: translateX(5px);
  background: linear-gradient(135deg, #5a6fd8 0%, #6a4190 100%);
}

.suggestion-item {
  width: 100%;
  text-align: left;
  background: #f8f9fa;
  border: 1px solid #e9ecef;
  padding: 10px 14px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 13px;
  font-weight: 500;
  color: #495057;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  gap: 8px;
  text-decoration: none;
  margin-bottom: 6px;
}

.suggestion-item:hover {
  background: #e9ecef;
  color: #495057;
  transform: translateX(3px);
  border-color: #667eea;
}

.suggestion-item:active {
  transform: translateX(3px) scale(0.98);
}

@media (max-width: 768px) {
  .sidebar {
    width: 100%;
    height: auto;
    border-right: none;
    border-bottom: 1px solid #e1e5e9;
  }
  
  .sidebar-nav {
    display: flex;
    overflow-x: auto;
    padding: 10px 20px;
  }
  
  .nav-section {
    margin-bottom: 0;
    margin-right: 30px;
    min-width: 200px;
  }
  
  .nav-list {
    display: flex;
    flex-direction: column;
  }
}
</style>
