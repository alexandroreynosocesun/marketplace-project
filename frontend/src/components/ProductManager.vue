<template>
  <div class="product-manager-container">
    <div class="header-actions">
      <button class="btn-back-chat" @click="volverAlChat">← Volver al chat</button>
      <h2>📦 Mis Productos</h2>
      <button @click="addProduct" class="btn-add-product">
        <span class="icon">➕</span> Agregar Nuevo Producto
      </button>
    </div>

    <div v-if="products.length === 0" class="empty-state">
      <p>No tienes productos listados aún.</p>
      <button @click="addProduct" class="btn-primary">Agregar tu primer producto</button>
    </div>

    <div v-else class="products-list">
      <div v-for="product in products" :key="product._id" class="product-card">
        <div v-if="product.stock === 0 || product.inhabilitado" class="agotado-banner">AGOTADO</div>
        <div class="product-images">
          <div v-if="product.imagen" class="single-image">
            <img :src="product.imagen" :alt="product.nombre" class="product-image" />
          </div>
          <div v-else class="no-image">
            <span class="no-image-icon">📷</span>
            <span class="no-image-text">Sin imagen</span>
          </div>
        </div>
        
        <div class="product-info">
          <h3 class="product-name">{{ product.nombre }}</h3>
          <p class="product-category">{{ product.categoria }}</p>
          <p class="product-description">{{ product.descripcion }}</p>
          <div class="product-price-stock">
            <span class="product-price">${{ product.precio }}</span>
            <span class="product-stock">Stock: {{ product.stock }}</span>
          </div>
          <div class="product-meta">
            <span class="product-estado">Estado: 
              <select v-model="product.estadoPedido" @change="changeOrderState(product, product.estadoPedido)" :disabled="product.stock === 0 || product.inhabilitado">
                <option value="pendiente">Pendiente</option>
                <option value="enviado">Enviado</option>
                <option value="entregado">Entregado</option>
              </select>
            </span>
            <span class="product-fecha">Fecha: {{ product.fechaPedido }}</span>
            <span class="product-total">Total: ${{ product.total }}</span>
          </div>
        </div>
        
        <div class="product-actions">
          <button @click="editProduct(product._id)" class="action-btn edit-btn" :disabled="product.stock === 0 || product.inhabilitado">Editar</button>
          <button @click="confirmDelete(product._id)" class="action-btn delete-btn">Eliminar</button>
          <button @click="markAsSold(product)" class="action-btn sell-btn" :disabled="product.stock === 0 || product.inhabilitado">Marcar como vendido</button>
        </div>
      </div>
    </div>

    <!-- Modal de Confirmación de Eliminación -->
    <div v-if="showDeleteConfirm" class="modal-overlay">
      <div class="modal-content">
        <h3>¿Eliminar producto?</h3>
        <p>Esta acción no se puede deshacer.</p>
        <div class="modal-actions">
          <button @click="deleteProduct" class="btn-delete">Eliminar</button>
          <button @click="showDeleteConfirm = false" class="btn-cancel">Cancelar</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const products = ref([])
const showDeleteConfirm = ref(false)
const productToDelete = ref(null)

onMounted(() => {
  loadProducts()
})

const loadProducts = async () => {
  try {
    const token = localStorage.getItem('access_token')
    if (!token) {
      console.error('No hay token de acceso')
      router.push('/login')
      return
    }

    const response = await fetch('http://localhost:5000/productos', {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })

    const data = await response.json()
    if (data.success) {
      products.value = data.productos
    } else {
      throw new Error(data.error || 'Error al cargar los productos')
    }
  } catch (error) {
    console.error('Error:', error)
    alert('Error al cargar los productos: ' + error.message)
  }
}

const addProduct = () => {
  router.push('/productos/nuevo')
}

const editProduct = (productId) => {
  router.push(`/productos/${productId}/editar`)
}

const confirmDelete = (productId) => {
  productToDelete.value = productId
  showDeleteConfirm.value = true
}

const deleteProduct = async () => {
  if (productToDelete.value) {
    try {
      const token = localStorage.getItem('access_token')
      if (!token) {
        console.error('No hay token de acceso')
        router.push('/login')
        return
      }

      const response = await fetch(`http://localhost:5000/productos/${productToDelete.value}`, {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${token}`
        }
      })

      const data = await response.json()
      if (data.success) {
        await loadProducts()
        showDeleteConfirm.value = false
        productToDelete.value = null
      } else {
        throw new Error(data.error || 'Error al eliminar el producto')
      }
    } catch (error) {
      console.error('Error:', error)
      alert('Error al eliminar el producto: ' + error.message)
    }
  }
}

const changeStock = (productId, change) => {
  const product = products.value.find(p => p._id === productId)
  if (product) {
    product.stock = Math.max(0, product.stock + change)
    updateStock(product)
  }
}

const updateStock = (product) => {
  const storedProducts = JSON.parse(localStorage.getItem('products') || '[]')
  const productIndex = storedProducts.findIndex(p => p._id === product._id)
  if (productIndex !== -1) {
    storedProducts[productIndex] = product
    localStorage.setItem('products', JSON.stringify(storedProducts))
  }
}

const changeOrderState = (product, newState) => {
  product.estadoPedido = newState
  updateProduct(product)
}

const markAsSold = (product) => {
  const cantidad = parseInt(prompt('¿Cuántas unidades quieres vender?', '1'))
  if (!cantidad || isNaN(cantidad) || cantidad < 1) return
  if (cantidad > product.stock) {
    alert('No hay suficiente stock disponible.')
    return
  }
  product.stock -= cantidad
  if (product.stock === 0) {
    product.inhabilitado = true
  }
  updateProduct(product)
}

const updateProduct = async (product) => {
  try {
    const token = localStorage.getItem('access_token')
    if (!token) {
      console.error('No hay token de acceso')
      router.push('/login')
      return
    }

    const response = await fetch(`http://localhost:5000/productos/${product._id}`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify(product)
    })

    const data = await response.json()
    if (data.success) {
      await loadProducts()
    } else {
      throw new Error(data.error || 'Error al actualizar el producto')
    }
  } catch (error) {
    console.error('Error:', error)
    alert('Error al actualizar el producto: ' + error.message)
  }
}

const volverAlChat = () => {
  router.push('/chat')
}
</script>

<style scoped>
.product-manager-container {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
  /* Permitir scroll vertical si hay muchos productos */
  min-height: 100vh;
  max-height: 100vh;
  overflow-y: auto;
}

.header-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
  padding-bottom: 20px;
  border-bottom: 1px solid #4a5568;
}

.header-actions h2 {
  color: white;
  margin: 0;
  font-size: 1.8rem;
}

.btn-add-product {
  background: #63b3ed;
  color: white;
  border: none;
  border-radius: 8px;
  padding: 12px 20px;
  cursor: pointer;
  font-size: 1rem;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 8px;
  transition: background 0.3s;
}

.btn-add-product:hover {
  background: #4299e1;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: #a0aec0;
}

.empty-state p {
  margin-bottom: 20px;
  font-size: 1.1rem;
}

.btn-primary {
  background: #63b3ed;
  color: white;
  border: none;
  border-radius: 8px;
  padding: 12px 24px;
  cursor: pointer;
  font-size: 1rem;
  font-weight: 600;
}

.products-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 20px;
}

.product-card {
  background: #1a202c;
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #4a5568;
  transition: all 0.3s;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.product-card:hover {
  border-color: #63b3ed;
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(0,0,0,0.3);
}

.product-images {
  position: relative;
  height: 200px;
  border-radius: 8px;
  overflow: hidden;
  background: #2d3748;
}

.single-image {
  height: 100%;
  width: 100%;
}

.product-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  border-radius: 8px;
}

.no-image {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #a0aec0;
  gap: 8px;
}

.no-image-icon {
  font-size: 2rem;
}

.no-image-text {
  font-size: 0.9rem;
}

.product-info {
  flex: 1;
}

.product-name {
  color: white;
  margin: 0 0 8px 0;
  font-size: 1.2rem;
  font-weight: 600;
}

.product-category {
  color: #63b3ed;
  margin: 0 0 8px 0;
  font-size: 0.9rem;
  font-weight: 500;
}

.product-description {
  color: #a0aec0;
  margin: 0 0 12px 0;
  font-size: 0.9rem;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.product-price-stock {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.product-price {
  color: #48bb78;
  font-weight: 600;
  font-size: 1.1rem;
}

.product-stock {
  color: #a0aec0;
  font-size: 0.9rem;
}

.product-meta {
  display: flex;
  flex-direction: column;
  gap: 4px;
  margin-top: 10px;
  color: #a0aec0;
  font-size: 0.95rem;
}

.product-meta select {
  background: #2d3748;
  color: white;
  border: 1px solid #4a5568;
  border-radius: 4px;
  padding: 4px 8px;
  margin-left: 6px;
}

.product-estado select {
  background: #2d3748;
  color: white;
  border: 1px solid #4a5568;
  border-radius: 4px;
  padding: 4px 8px;
  font-size: 0.8rem;
  cursor: pointer;
}

.product-estado select:focus {
  outline: none;
  border-color: #63b3ed;
}

.product-actions {
  display: flex;
  gap: 8px;
  align-items: center;
  flex-wrap: wrap;
}

.action-btn {
  padding: 8px 16px;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.9rem;
  font-weight: 500;
  transition: all 0.3s;
}

.edit-btn {
  background: #63b3ed;
  color: white;
}

.edit-btn:hover {
  background: #4299e1;
}

.delete-btn {
  background: #e53e3e;
  color: white;
}

.delete-btn:hover {
  background: #c53030;
}

.sell-btn {
  background: #48bb78;
  color: white;
}

.sell-btn:hover {
  background: #3182ce;
}

.sell-btn:disabled {
  background: #a0aec0;
  color: #2d3748;
  cursor: not-allowed;
}

.stock-control {
  display: flex;
  align-items: center;
  gap: 4px;
  margin-left: auto;
}

.stock-btn {
  background: #4a5568;
  color: white;
  border: none;
  border-radius: 4px;
  width: 28px;
  height: 28px;
  cursor: pointer;
  font-size: 1rem;
  font-weight: 600;
  transition: background 0.3s;
}

.stock-btn:hover {
  background: #2d3748;
}

.stock-input {
  width: 50px;
  text-align: center;
  padding: 4px 8px;
  border: 1px solid #4a5568;
  border-radius: 4px;
  background: #2d3748;
  color: white;
  font-size: 0.9rem;
}

.stock-input:focus {
  outline: none;
  border-color: #63b3ed;
}

.agotado-banner {
  background: #e53e3e;
  color: white;
  font-weight: bold;
  text-align: center;
  padding: 6px 0;
  border-radius: 8px 8px 0 0;
  letter-spacing: 2px;
  font-size: 1.1rem;
  margin-bottom: 8px;
}

/* Modal de confirmación */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: #1a202c;
  color: white;
  padding: 30px;
  border-radius: 12px;
  max-width: 400px;
  text-align: center;
}

.modal-content h3 {
  margin: 0 0 12px 0;
  color: white;
}

.modal-content p {
  margin: 0 0 20px 0;
  color: #a0aec0;
}

.modal-actions {
  display: flex;
  gap: 12px;
  justify-content: center;
}

.btn-delete {
  background: #e53e3e;
  color: white;
  border: none;
  border-radius: 6px;
  padding: 10px 20px;
  cursor: pointer;
  font-weight: 600;
}

.btn-delete:hover {
  background: #c53030;
}

.btn-cancel {
  background: #4a5568;
  color: white;
  border: none;
  border-radius: 6px;
  padding: 10px 20px;
  cursor: pointer;
}

.btn-cancel:hover {
  background: #2d3748;
}

/* Responsive */
@media (max-width: 768px) {
  .products-list {
    grid-template-columns: 1fr;
  }
  
  .header-actions {
    flex-direction: column;
    gap: 16px;
    align-items: stretch;
  }
  
  .product-actions {
    justify-content: center;
  }
  
  .stock-control {
    margin-left: 0;
    margin-top: 8px;
  }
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
</style>
