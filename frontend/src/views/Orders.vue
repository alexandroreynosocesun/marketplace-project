<template>
  <div class="orders-page">
    <div class="orders-header">
      <h1>📋 Mis Pedidos</h1>
      <p>Gestiona tus compras y ventas</p>
    </div>

    <div class="orders-tabs">
      <button 
        @click="activeTab = 'purchases'"
        :class="['tab-btn', { active: activeTab === 'purchases' }]"
      >
        🛒 Mis Compras
      </button>
      <button 
        @click="activeTab = 'sales'"
        :class="['tab-btn', { active: activeTab === 'sales' }]"
      >
        💰 Mis Ventas
      </button>
    </div>

    <!-- Mis Compras -->
    <div v-if="activeTab === 'purchases'" class="orders-section">
      <div class="section-header">
        <h2>🛒 Mis Compras</h2>
        <div class="filters">
          <select v-model="purchaseFilter" @change="filterPurchases">
            <option value="">Todos los estados</option>
            <option value="pending">Pendiente</option>
            <option value="confirmed">Confirmado</option>
            <option value="shipped">Enviado</option>
            <option value="delivered">Entregado</option>
            <option value="cancelled">Cancelado</option>
          </select>
        </div>
      </div>

      <div v-if="loading" class="loading">
        <p>⏳ Cargando pedidos...</p>
      </div>

      <div v-else-if="purchases.length === 0" class="empty-state">
        <h3>🛒 No tienes compras aún</h3>
        <p>Comienza explorando productos en el marketplace</p>
        <router-link to="/search" class="btn-primary">🔍 Buscar Productos</router-link>
      </div>

      <div v-else class="orders-list">
        <div v-for="order in filteredPurchases" :key="order._id" class="order-card">
          <div class="order-header">
            <div class="order-info">
              <h3>Pedido #{{ order.orderNumber }}</h3>
              <p class="order-date">{{ formatDate(order.createdAt) }}</p>
            </div>
            <div class="order-status">
              <span :class="['status-badge', order.status]">{{ getStatusText(order.status) }}</span>
            </div>
          </div>

          <div class="order-items">
            <div v-for="item in order.items" :key="item._id" class="order-item">
              <img :src="item.product.imagen || '/placeholder.jpg'" :alt="item.product.nombre" />
              <div class="item-info">
                <h4>{{ item.product.nombre }}</h4>
                <p class="item-price">${{ item.product.precio }} x {{ item.quantity }}</p>
                <p class="item-vendor">Vendedor: {{ item.product.vendedor_nombre }}</p>
              </div>
              <div class="item-total">
                ${{ (item.product.precio * item.quantity).toFixed(2) }}
              </div>
            </div>
          </div>

          <div class="order-footer">
            <div class="order-total">
              <span>Total:</span>
              <span class="total-amount">${{ order.total }}</span>
            </div>
            <div class="order-actions">
              <button @click="viewOrderDetails(order)" class="btn-secondary">👁️ Ver Detalles</button>
              <button v-if="order.status === 'delivered'" @click="leaveReview(order)" class="btn-primary">⭐ Dejar Reseña</button>
              <button v-if="order.status === 'pending'" @click="cancelOrder(order)" class="btn-danger">❌ Cancelar</button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Mis Ventas -->
    <div v-if="activeTab === 'sales'" class="orders-section">
      <div class="section-header">
        <h2>💰 Mis Ventas</h2>
        <div class="filters">
          <select v-model="saleFilter" @change="filterSales">
            <option value="">Todos los estados</option>
            <option value="pending">Pendiente</option>
            <option value="confirmed">Confirmado</option>
            <option value="shipped">Enviado</option>
            <option value="delivered">Entregado</option>
            <option value="cancelled">Cancelado</option>
          </select>
        </div>
      </div>

      <div v-if="loading" class="loading">
        <p>⏳ Cargando ventas...</p>
      </div>

      <div v-else-if="sales.length === 0" class="empty-state">
        <h3>💰 No tienes ventas aún</h3>
        <p>Comienza agregando productos para vender</p>
        <router-link to="/my-products" class="btn-primary">📦 Agregar Producto</router-link>
      </div>

      <div v-else class="orders-list">
        <div v-for="order in filteredSales" :key="order._id" class="order-card">
          <div class="order-header">
            <div class="order-info">
              <h3>Venta #{{ order.orderNumber }}</h3>
              <p class="order-date">{{ formatDate(order.createdAt) }}</p>
            </div>
            <div class="order-status">
              <span :class="['status-badge', order.status]">{{ getStatusText(order.status) }}</span>
            </div>
          </div>

          <div class="order-items">
            <div v-for="item in order.items" :key="item._id" class="order-item">
              <img :src="item.product.imagen || '/placeholder.jpg'" :alt="item.product.nombre" />
              <div class="item-info">
                <h4>{{ item.product.nombre }}</h4>
                <p class="item-price">${{ item.product.precio }} x {{ item.quantity }}</p>
                <p class="item-buyer">Comprador: {{ order.buyer.username }}</p>
              </div>
              <div class="item-total">
                ${{ (item.product.precio * item.quantity).toFixed(2) }}
              </div>
            </div>
          </div>

          <div class="order-footer">
            <div class="order-total">
              <span>Total:</span>
              <span class="total-amount">${{ order.total }}</span>
            </div>
            <div class="order-actions">
              <button @click="viewOrderDetails(order)" class="btn-secondary">👁️ Ver Detalles</button>
              <button v-if="order.status === 'pending'" @click="confirmOrder(order)" class="btn-success">✅ Confirmar</button>
              <button v-if="order.status === 'confirmed'" @click="shipOrder(order)" class="btn-primary">📦 Marcar como Enviado</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const activeTab = ref('purchases')
const loading = ref(false)
const purchaseFilter = ref('')
const saleFilter = ref('')

const purchases = ref([])
const sales = ref([])

onMounted(() => {
  loadOrders()
})

const loadOrders = async () => {
  loading.value = true
  
  try {
    const token = localStorage.getItem('token')
    const user = JSON.parse(localStorage.getItem('user'))
    
    // Cargar compras del usuario
    const purchasesResponse = await fetch(`http://localhost:5000/orders/purchases/${user._id}`, {
      headers: { 'Authorization': `Bearer ${token}` }
    })
    const purchasesData = await purchasesResponse.json()
    if (purchasesData.success) {
      purchases.value = purchasesData.orders
    }

    // Cargar ventas del usuario
    const salesResponse = await fetch(`http://localhost:5000/orders/sales/${user._id}`, {
      headers: { 'Authorization': `Bearer ${token}` }
    })
    const salesData = await salesResponse.json()
    if (salesData.success) {
      sales.value = salesData.orders
    }

    // Simular datos para demostración
    if (purchases.value.length === 0) {
      purchases.value = [
        {
          _id: '1',
          orderNumber: 'ORD-001',
          status: 'delivered',
          createdAt: new Date('2024-01-15'),
          total: 299.99,
          items: [
            {
              _id: '1',
              quantity: 1,
              product: {
                _id: '1',
                nombre: 'Laptop Gaming',
                precio: 299.99,
                imagen: '/placeholder.jpg',
                vendedor_nombre: 'TechStore'
              }
            }
          ]
        }
      ]
    }

    if (sales.value.length === 0) {
      sales.value = [
        {
          _id: '2',
          orderNumber: 'SALE-001',
          status: 'confirmed',
          createdAt: new Date('2024-01-20'),
          total: 150.00,
          buyer: { username: 'Juan123' },
          items: [
            {
              _id: '2',
              quantity: 2,
              product: {
                _id: '2',
                nombre: 'Auriculares Bluetooth',
                precio: 75.00,
                imagen: '/placeholder.jpg'
              }
            }
          ]
        }
      ]
    }
  } catch (error) {
    console.error('Error cargando pedidos:', error)
  } finally {
    loading.value = false
  }
}

const filteredPurchases = computed(() => {
  if (!purchaseFilter.value) return purchases.value
  return purchases.value.filter(order => order.status === purchaseFilter.value)
})

const filteredSales = computed(() => {
  if (!saleFilter.value) return sales.value
  return sales.value.filter(order => order.status === saleFilter.value)
})

const filterPurchases = () => {
  // La lógica de filtrado se maneja en el computed
}

const filterSales = () => {
  // La lógica de filtrado se maneja en el computed
}

const formatDate = (date) => {
  return new Date(date).toLocaleDateString('es-ES', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })
}

const getStatusText = (status) => {
  const statusMap = {
    pending: 'Pendiente',
    confirmed: 'Confirmado',
    shipped: 'Enviado',
    delivered: 'Entregado',
    cancelled: 'Cancelado'
  }
  return statusMap[status] || status
}

const viewOrderDetails = (order) => {
  alert(`Ver detalles del pedido: ${order.orderNumber}`)
}

const leaveReview = (order) => {
  alert(`Dejar reseña para el pedido: ${order.orderNumber}`)
}

const cancelOrder = (order) => {
  if (confirm('¿Estás seguro de que quieres cancelar este pedido?')) {
    alert(`Cancelando pedido: ${order.orderNumber}`)
  }
}

const confirmOrder = (order) => {
  if (confirm('¿Confirmar este pedido?')) {
    alert(`Confirmando pedido: ${order.orderNumber}`)
  }
}

const shipOrder = (order) => {
  if (confirm('¿Marcar como enviado este pedido?')) {
    alert(`Marcando como enviado: ${order.orderNumber}`)
  }
}
</script>

<style scoped>
.orders-page {
  padding: 20px;
}

.orders-header {
  margin-bottom: 30px;
}

.orders-header h1 {
  margin: 0 0 10px 0;
  color: #333;
}

.orders-header p {
  color: #666;
  font-size: 1.1rem;
}

.orders-tabs {
  display: flex;
  gap: 10px;
  margin-bottom: 30px;
}

.tab-btn {
  padding: 12px 24px;
  border: 2px solid #e1e5e9;
  background: #f8f9fa;
  color: #333;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.3s;
}

.tab-btn.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-color: transparent;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.section-header h2 {
  margin: 0;
  color: #333;
}

.filters select {
  padding: 8px 12px;
  border: 2px solid #e1e5e9;
  border-radius: 6px;
  background: white;
}

.loading, .empty-state {
  text-align: center;
  padding: 60px 20px;
  color: #666;
}

.orders-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.order-card {
  background: white;
  border-radius: 15px;
  padding: 25px;
  box-shadow: 0 4px 15px rgba(0,0,0,0.1);
}

.order-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 15px;
  border-bottom: 1px solid #f0f0f0;
}

.order-info h3 {
  margin: 0 0 5px 0;
  color: #333;
}

.order-date {
  margin: 0;
  color: #666;
  font-size: 0.9rem;
}

.status-badge {
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 0.8rem;
  font-weight: 600;
}

.status-badge.pending {
  background: #fff3cd;
  color: #856404;
}

.status-badge.confirmed {
  background: #d1ecf1;
  color: #0c5460;
}

.status-badge.shipped {
  background: #d4edda;
  color: #155724;
}

.status-badge.delivered {
  background: #d1e7dd;
  color: #0f5132;
}

.status-badge.cancelled {
  background: #f8d7da;
  color: #721c24;
}

.order-items {
  display: flex;
  flex-direction: column;
  gap: 15px;
  margin-bottom: 20px;
}

.order-item {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 10px;
}

.order-item img {
  width: 60px;
  height: 60px;
  object-fit: cover;
  border-radius: 8px;
}

.item-info {
  flex: 1;
}

.item-info h4 {
  margin: 0 0 5px 0;
  color: #333;
}

.item-price, .item-vendor, .item-buyer {
  margin: 0 0 3px 0;
  color: #666;
  font-size: 0.9rem;
}

.item-total {
  font-weight: bold;
  color: #667eea;
  font-size: 1.1rem;
}

.order-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 20px;
  border-top: 1px solid #f0f0f0;
}

.order-total {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 1.1rem;
  color: #333;
}

.total-amount {
  font-weight: bold;
  color: #667eea;
  font-size: 1.3rem;
}

.order-actions {
  display: flex;
  gap: 10px;
}

.btn-primary,
.btn-secondary,
.btn-success,
.btn-danger {
  padding: 8px 16px;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 600;
  border: none;
  font-size: 0.9rem;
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

.btn-danger {
  background: #dc3545;
  color: white;
}

@media (max-width: 768px) {
  .section-header {
    flex-direction: column;
    gap: 15px;
    align-items: stretch;
  }
  
  .order-header {
    flex-direction: column;
    gap: 10px;
    align-items: flex-start;
  }
  
  .order-footer {
    flex-direction: column;
    gap: 15px;
    align-items: stretch;
  }
  
  .order-actions {
    justify-content: center;
  }
}
</style>
