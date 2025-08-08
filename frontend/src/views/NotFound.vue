<template>
  <div class="not-found-page">
    <div class="not-found-content">
      <div class="error-icon">404</div>
      <h1>😵 Página no encontrada</h1>
      <p>Lo sentimos, la página que buscas no existe o ha sido movida.</p>
      
      <div class="actions">
        <button @click="goBack" class="btn-secondary">
          ← Volver atrás
        </button>
        <router-link to="/dashboard" class="btn-primary">
          🏠 Ir al Dashboard
        </router-link>
      </div>

      <div class="suggestions">
        <h3>💡 ¿Qué puedes hacer?</h3>
        <ul>
          <li>
            <router-link to="/search">🔍 Buscar productos</router-link>
          </li>
          <li>
            <router-link to="/my-products">📦 Gestionar mis productos</router-link>
          </li>
          <li>
            <router-link to="/chat">💬 Usar el ChatBot</router-link>
          </li>
          <li>
            <router-link to="/profile">👤 Ver mi perfil</router-link>
          </li>
        </ul>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'

const router = useRouter()

const goBack = () => {
  router.back()
}
</script>

<style scoped>
.not-found-page {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.not-found-content {
  background: white;
  border-radius: 20px;
  padding: 40px;
  text-align: center;
  box-shadow: 0 20px 40px rgba(0,0,0,0.1);
  max-width: 500px;
  width: 100%;
}

.error-icon {
  font-size: 6rem;
  font-weight: bold;
  color: #667eea;
  margin-bottom: 20px;
  text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
}

.not-found-content h1 {
  margin: 0 0 15px 0;
  color: #333;
  font-size: 2rem;
}

.not-found-content p {
  color: #666;
  font-size: 1.1rem;
  margin-bottom: 30px;
  line-height: 1.6;
}

.actions {
  display: flex;
  gap: 15px;
  justify-content: center;
  margin-bottom: 40px;
  flex-wrap: wrap;
}

.btn-primary,
.btn-secondary {
  padding: 12px 24px;
  border-radius: 8px;
  text-decoration: none;
  font-weight: 600;
  transition: transform 0.2s;
}

.btn-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
}

.btn-secondary {
  background: #f8f9fa;
  color: #333;
  border: 2px solid #e1e5e9;
}

.btn-primary:hover,
.btn-secondary:hover {
  transform: translateY(-2px);
}

.suggestions {
  text-align: left;
  background: #f8f9fa;
  border-radius: 10px;
  padding: 20px;
}

.suggestions h3 {
  margin: 0 0 15px 0;
  color: #333;
  font-size: 1.2rem;
}

.suggestions ul {
  list-style: none;
  padding: 0;
  margin: 0;
}

.suggestions li {
  margin-bottom: 10px;
}

.suggestions a {
  color: #667eea;
  text-decoration: none;
  font-weight: 600;
  transition: color 0.3s;
}

.suggestions a:hover {
  color: #764ba2;
}

@media (max-width: 768px) {
  .not-found-content {
    padding: 30px 20px;
  }
  
  .error-icon {
    font-size: 4rem;
  }
  
  .not-found-content h1 {
    font-size: 1.5rem;
  }
  
  .actions {
    flex-direction: column;
  }
}
</style>
