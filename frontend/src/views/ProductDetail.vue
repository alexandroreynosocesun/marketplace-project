<template>
  <div class="product-detail-page">
    <div v-if="loading" class="loading">
      <p>⏳ Cargando producto...</p>
    </div>

    <div v-else-if="!product" class="not-found">
      <h2>❌ Producto no encontrado</h2>
      <p>El producto que buscas no existe o ha sido eliminado.</p>
      <router-link to="/search" class="btn-primary">🔍 Volver a buscar</router-link>
    </div>

    <div v-else class="product-detail">
      <div class="product-header">
        <button @click="goBack" class="btn-back">← Volver</button>
        <h1>{{ product.nombre }}</h1>
      </div>

      <div class="product-content">
        <div class="product-images">
          <div class="main-image">
            <img :src="product.imagen || '/placeholder.jpg'" :alt="product.nombre" />
          </div>
        </div>

        <div class="product-info">
          <div class="product-price">
            <span class="price-label">Precio:</span>
            <span class="price-value">💰 ${{ product.precio }}</span>
          </div>

          <div class="product-stats">
            <div class="stat">
              <span class="stat-label">📦 Stock:</span>
              <span class="stat-value" :class="{ 'low-stock': product.stock < 5 }">
                {{ product.stock }} unidades
              </span>
            </div>
            <div class="stat">
              <span class="stat-label">🏷️ Categoría:</span>
              <span class="stat-value">{{ product.categoria }}</span>
            </div>
            <div class="stat">
              <span class="stat-label">📍 Ubicación:</span>
              <span class="stat-value">{{ product.ubicacion || 'No especificada' }}</span>
            </div>
          </div>

          <div class="product-description">
            <h3>📄 Descripción</h3>
            <p>{{ product.descripcion }}</p>
          </div>

          <div class="vendor-info">
            <h3>👤 Información del Vendedor</h3>
            <div class="vendor-card">
              <div class="vendor-avatar">👤</div>
              <div class="vendor-details">
                <h4>{{ product.vendedor_nombre }}</h4>
                <p>Vendedor verificado</p>
                <div class="vendor-stats">
                  <span>⭐ 4.8 (120 reseñas)</span>
                  <span>📦 45 productos</span>
                </div>
              </div>
            </div>
          </div>

          <div class="product-actions">
            <button @click="contactVendor" class="btn-primary">
              💬 Contactar Vendedor
            </button>
            <button @click="addToCart" class="btn-secondary" :disabled="product.stock === 0">
              🛒 Agregar al Carrito
            </button>
            <button @click="buyNow" class="btn-success" :disabled="product.stock === 0">
              🚀 Comprar Ahora
            </button>
          </div>

          <div v-if="product.stock === 0" class="out-of-stock">
            <p>⚠️ Este producto está agotado</p>
          </div>
        </div>
      </div>

      <div class="product-extra">
        <div class="reviews-section">
          <h3>⭐ Reseñas (120)</h3>
          <div class="reviews-summary">
            <div class="rating-overview">
              <div class="average-rating">
                <span class="rating-number">4.8</span>
                <div class="stars">⭐⭐⭐⭐⭐</div>
                <span class="total-reviews">de 120 reseñas</span>
              </div>
            </div>
            <div class="rating-bars">
              <div class="rating-bar">
                <span>5 estrellas</span>
                <div class="bar">
                  <div class="bar-fill" style="width: 80%"></div>
                </div>
                <span>96</span>
              </div>
              <div class="rating-bar">
                <span>4 estrellas</span>
                <div class="bar">
                  <div class="bar-fill" style="width: 15%"></div>
                </div>
                <span>18</span>
              </div>
              <div class="rating-bar">
                <span>3 estrellas</span>
                <div class="bar">
                  <div class="bar-fill" style="width: 3%"></div>
                </div>
                <span>4</span>
              </div>
              <div class="rating-bar">
                <span>2 estrellas</span>
                <div class="bar">
                  <div class="bar-fill" style="width: 1%"></div>
                </div>
                <span>1</span>
              </div>
              <div class="rating-bar">
                <span>1 estrella</span>
                <div class="bar">
                  <div class="bar-fill" style="width: 1%"></div>
                </div>
                <span>1</span>
              </div>
            </div>
          </div>
        </div>

        <div class="similar-products">
          <h3>🔄 Productos Similares</h3>
          <div class="similar-grid">
            <div v-for="similar in similarProducts" :key="similar._id" class="similar-product">
              <img :src="similar.imagen || '/placeholder.jpg'" :alt="similar.nombre" />
              <div class="similar-info">
                <h4>{{ similar.nombre }}</h4>
                <p class="similar-price">${{ similar.precio }}</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()

const product = ref(null)
const loading = ref(true)
const similarProducts = ref([])

onMounted(() => {
  loadProduct()
})

const loadProduct = async () => {
  try {
    const response = await fetch(`http://localhost:5000/productos/${route.params.id}`)
    const data = await response.json()
    
    if (data.success) {
      product.value = data.producto
      loadSimilarProducts()
    } else {
      product.value = null
    }
  } catch (error) {
    console.error('Error cargando producto:', error)
    product.value = null
  } finally {
    loading.value = false
  }
}

const loadSimilarProducts = async () => {
  try {
    const response = await fetch(`http://localhost:5000/productos/buscar?categoria=${product.value.categoria}&limit=4`)
    const data = await response.json()
    
    if (data.success) {
      similarProducts.value = data.productos.filter(p => p._id !== product.value._id).slice(0, 4)
    }
  } catch (error) {
    console.error('Error cargando productos similares:', error)
  }
}

const goBack = () => {
  router.back()
}

const contactVendor = () => {
  alert(`Contactando al vendedor: ${product.value.vendedor_nombre}`)
}

const addToCart = () => {
  alert('🛒 Producto agregado al carrito')
}

const buyNow = () => {
  alert('🚀 Redirigiendo al proceso de compra...')
}
</script>

<style scoped>
.product-detail-page {
  padding: 20px;
}

.loading, .not-found {
  text-align: center;
  padding: 60px 20px;
  color: #666;
}

.product-header {
  display: flex;
  align-items: center;
  gap: 20px;
  margin-bottom: 30px;
}

.btn-back {
  background: #f8f9fa;
  color: #333;
  border: 2px solid #e1e5e9;
  padding: 10px 20px;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
}

.product-header h1 {
  margin: 0;
  color: #333;
}

.product-content {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 40px;
  margin-bottom: 40px;
}

.product-images {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.main-image img {
  width: 100%;
  border-radius: 15px;
  box-shadow: 0 4px 15px rgba(0,0,0,0.1);
}

.product-info {
  display: flex;
  flex-direction: column;
  gap: 25px;
}

.product-price {
  display: flex;
  align-items: center;
  gap: 15px;
}

.price-label {
  font-size: 1.1rem;
  color: #666;
}

.price-value {
  font-size: 2rem;
  font-weight: bold;
  color: #667eea;
}

.product-stats {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.stat {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 0;
  border-bottom: 1px solid #f0f0f0;
}

.stat-label {
  color: #666;
  font-weight: 600;
}

.stat-value {
  color: #333;
  font-weight: 600;
}

.low-stock {
  color: #ffc107;
}

.product-description h3,
.vendor-info h3 {
  margin: 0 0 15px 0;
  color: #333;
}

.product-description p {
  color: #666;
  line-height: 1.6;
}

.vendor-card {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 10px;
}

.vendor-avatar {
  font-size: 2rem;
}

.vendor-details h4 {
  margin: 0 0 5px 0;
  color: #333;
}

.vendor-details p {
  margin: 0 0 10px 0;
  color: #28a745;
  font-weight: 600;
}

.vendor-stats {
  display: flex;
  gap: 15px;
  font-size: 0.9rem;
  color: #666;
}

.product-actions {
  display: flex;
  gap: 15px;
  flex-wrap: wrap;
}

.btn-primary,
.btn-secondary,
.btn-success {
  padding: 12px 20px;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
  border: none;
  flex: 1;
  min-width: 150px;
}

.btn-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.btn-secondary {
  background: #f8f9fa;
  color: #333;
  border: 2px solid #e1e5e9;
}

.btn-success {
  background: #28a745;
  color: white;
}

.out-of-stock {
  text-align: center;
  padding: 15px;
  background: #fff3cd;
  color: #856404;
  border-radius: 8px;
  border: 1px solid #ffeaa7;
}

.product-extra {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 40px;
}

.reviews-section,
.similar-products {
  background: white;
  border-radius: 15px;
  padding: 25px;
  box-shadow: 0 4px 15px rgba(0,0,0,0.1);
}

.reviews-section h3,
.similar-products h3 {
  margin: 0 0 20px 0;
  color: #333;
}

.rating-overview {
  text-align: center;
  margin-bottom: 20px;
}

.average-rating {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 5px;
}

.rating-number {
  font-size: 2rem;
  font-weight: bold;
  color: #667eea;
}

.stars {
  font-size: 1.5rem;
}

.total-reviews {
  color: #666;
  font-size: 0.9rem;
}

.rating-bars {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.rating-bar {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 0.9rem;
}

.rating-bar span:first-child {
  width: 80px;
  color: #666;
}

.bar {
  flex: 1;
  height: 8px;
  background: #f0f0f0;
  border-radius: 4px;
  overflow: hidden;
}

.bar-fill {
  height: 100%;
  background: #ffc107;
  border-radius: 4px;
}

.rating-bar span:last-child {
  width: 30px;
  text-align: right;
  color: #666;
}

.similar-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 15px;
}

.similar-product {
  text-align: center;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 10px;
  transition: transform 0.2s;
  cursor: pointer;
}

.similar-product:hover {
  transform: translateY(-2px);
}

.similar-product img {
  width: 100%;
  height: 100px;
  object-fit: cover;
  border-radius: 8px;
  margin-bottom: 10px;
}

.similar-info h4 {
  margin: 0 0 5px 0;
  font-size: 0.9rem;
  color: #333;
}

.similar-price {
  color: #667eea;
  font-weight: bold;
  margin: 0;
}

@media (max-width: 768px) {
  .product-content {
    grid-template-columns: 1fr;
  }
  
  .product-extra {
    grid-template-columns: 1fr;
  }
  
  .product-actions {
    flex-direction: column;
  }
  
  .similar-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
