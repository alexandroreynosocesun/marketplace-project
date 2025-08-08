<template>
  <div class="purchase-page">
    <div class="purchase-container">
      <!-- Header -->
      <header class="purchase-header">
        <h1>🛒 Comprar Producto</h1>
        <button @click="goBack" class="btn-back">← Volver</button>
      </header>

      <!-- Contenido principal -->
      <div class="purchase-content">
        <!-- Resumen del producto -->
        <div class="product-summary">
          <div class="product-image">
            <img :src="product?.imagen || '/placeholder.jpg'" :alt="product?.nombre" />
          </div>
          <div class="product-details">
            <h2>{{ product?.nombre }}</h2>
            <p class="product-description">{{ product?.descripcion }}</p>
            <div class="product-meta">
              <span class="category">{{ product?.categoria }}</span>
              <span class="stock">Stock: {{ product?.stock }}</span>
            </div>
            <div class="price-section">
              <span class="price">${{ product?.precio }}</span>
              <span class="price-label">Precio unitario</span>
            </div>
          </div>
        </div>

        <!-- Formulario de compra -->
        <form @submit.prevent="processPurchase" class="purchase-form">
          <div class="form-section">
            <h3>📦 Detalles de la Compra</h3>
            
            <div class="form-group">
              <label for="quantity">Cantidad:</label>
              <input 
                id="quantity"
                v-model.number="purchaseData.quantity"
                type="number"
                min="1"
                :max="product?.stock"
                required
                class="form-input"
                @input="updateTotals"
              />
              <small class="form-help">Máximo disponible: {{ product?.stock }}</small>
            </div>
          </div>

          <div class="form-section">
            <h3>📍 Información de Envío</h3>
            
            <div class="form-group">
              <label for="shipping_address">Dirección de envío:</label>
              <textarea 
                id="shipping_address"
                v-model="purchaseData.shipping_address"
                required
                placeholder="Ingresa tu dirección completa"
                class="form-textarea"
                rows="3"
              ></textarea>
            </div>
            
            <div class="form-group">
              <label for="phone">Teléfono de contacto:</label>
              <input 
                id="phone"
                v-model="purchaseData.phone"
                type="tel"
                required
                placeholder="+1 234 567 8900"
                class="form-input"
              />
            </div>
          </div>

          <div class="form-section">
            <h3>💳 Método de Pago</h3>
            
            <div class="form-group">
              <label for="payment_method">Selecciona tu método de pago:</label>
              <select 
                id="payment_method"
                v-model="purchaseData.payment_method"
                required
                class="form-select"
              >
                <option value="">Selecciona método de pago</option>
                <option value="credit_card">💳 Tarjeta de Crédito</option>
                <option value="debit_card">💳 Tarjeta de Débito</option>
                <option value="paypal">PayPal</option>
                <option value="cash_on_delivery">💵 Pago en efectivo</option>
              </select>
            </div>
          </div>

          <!-- Resumen de la compra -->
          <div class="purchase-summary">
            <h3>📋 Resumen de la Compra</h3>
            <div class="summary-items">
              <div class="summary-item">
                <span>Subtotal:</span>
                <span>${{ subtotal.toFixed(2) }}</span>
              </div>
              <div class="summary-item">
                <span>Envío:</span>
                <span>${{ shipping.toFixed(2) }}</span>
              </div>
              <div class="summary-item total">
                <span>Total:</span>
                <span>${{ total.toFixed(2) }}</span>
              </div>
            </div>
          </div>

          <!-- Botones de acción -->
          <div class="form-actions">
            <button type="button" @click="goBack" class="btn-cancel">
              Cancelar
            </button>
            <button type="submit" class="btn-confirm" :disabled="isProcessingPurchase || !isFormValid">
              {{ isProcessingPurchase ? 'Procesando...' : 'Confirmar Compra' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const product = ref(null)
const isProcessingPurchase = ref(false)
const currentUser = ref(null)

const purchaseData = ref({
  quantity: 1,
  shipping_address: '',
  phone: '',
  payment_method: ''
})

onMounted(() => {
  loadProduct()
  loadUserData()
})

const loadProduct = () => {
  const savedProduct = localStorage.getItem('purchase_product')
  if (savedProduct) {
    try {
      product.value = JSON.parse(savedProduct)
    } catch (e) {
      console.error('Error loading product:', e)
      goBack()
    }
  } else {
    goBack()
  }
}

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
      // Pre-llenar datos del usuario
      purchaseData.value.shipping_address = data.user.address || ''
      purchaseData.value.phone = data.user.phone || ''
    }
  } catch (error) {
    console.error('Error cargando datos del usuario:', error)
  }
}

const goBack = () => {
  localStorage.removeItem('purchase_product')
  router.go(-1)
}

const updateTotals = () => {
  // Esta función se ejecuta cuando cambia la cantidad
  // Los computed properties se actualizan automáticamente
}

const processPurchase = async () => {
  if (!product.value || !isFormValid.value) return
  
  isProcessingPurchase.value = true
  
  try {
    const token = localStorage.getItem('access_token')
    if (!token) {
      throw new Error('No hay token de acceso')
    }

    // Preparar datos para el backend
    const compraData = {
      producto_id: product.value._id,
      cantidad: purchaseData.value.quantity,
      datos_compra: {
        shipping_address: purchaseData.value.shipping_address,
        phone: purchaseData.value.phone,
        payment_method: purchaseData.value.payment_method,
        total: total.value
      }
    }

    // Enviar compra al backend
    const response = await fetch('http://localhost:5000/compras/procesar', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify(compraData)
    })

    const result = await response.json()

    if (result.success) {
      // Mostrar mensaje de éxito
      alert(`¡Compra exitosa! 🎉 Tu pedido de ${purchaseData.value.quantity} ${product.value.nombre} ha sido procesado. Nuevo stock: ${result.data.nuevo_stock}`)
      
      // Limpiar localStorage y regresar
      goBack()
    } else {
      // Mostrar error del backend
      alert(`Error: ${result.error}`)
    }
    
  } catch (error) {
    console.error('Error procesando compra:', error)
    alert('Lo siento, hubo un error al procesar tu compra. Por favor, intenta de nuevo.')
  } finally {
    isProcessingPurchase.value = false
  }
}

// Computed properties
const subtotal = computed(() => {
  if (!product.value || !purchaseData.value.quantity) return 0
  return product.value.precio * purchaseData.value.quantity
})

const shipping = computed(() => {
  return purchaseData.value.quantity > 0 ? 5.99 : 0
})

const total = computed(() => {
  return subtotal.value + shipping.value
})

const isFormValid = computed(() => {
  return purchaseData.value.quantity > 0 &&
         purchaseData.value.quantity <= (product.value?.stock || 0) &&
         purchaseData.value.shipping_address.trim() !== '' &&
         purchaseData.value.phone.trim() !== '' &&
         purchaseData.value.payment_method !== ''
})
</script>

<style scoped>
.purchase-page {
  min-height: 100vh;
  background: #1a202c;
  padding: 20px;
  overflow-y: auto;
}

.purchase-container {
  max-width: 900px;
  margin: 0 auto;
  background: #2d3748;
  border-radius: 12px;
  border: 1px solid #4a5568;
  overflow: hidden;
}

.purchase-header {
  background: #4a5568;
  color: white;
  padding: 24px 32px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.purchase-header h1 {
  margin: 0;
  font-size: 1.8rem;
  font-weight: 600;
}

.btn-back {
  background: #63b3ed;
  color: white;
  border: none;
  padding: 10px 16px;
  border-radius: 8px;
  font-size: 0.9rem;
  cursor: pointer;
  transition: background 0.3s;
}

.btn-back:hover {
  background: #4299e1;
}

.purchase-content {
  padding: 32px;
  max-height: calc(100vh - 200px);
  overflow-y: auto;
}

.product-summary {
  display: flex;
  gap: 24px;
  margin-bottom: 32px;
  padding: 24px;
  background: #4a5568;
  border-radius: 8px;
  border: 1px solid #2d3748;
}

.product-image {
  flex-shrink: 0;
}

.product-image img {
  width: 120px;
  height: 120px;
  object-fit: cover;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.product-details {
  flex: 1;
}

.product-details h2 {
  margin: 0 0 8px 0;
  color: white;
  font-size: 1.5rem;
  font-weight: 600;
}

.product-description {
  color: #a0aec0;
  margin: 0 0 12px 0;
  line-height: 1.5;
  font-size: 0.9rem;
}

.product-meta {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
}

.category {
  background: #2d3748;
  color: #a0aec0;
  padding: 4px 10px;
  border-radius: 16px;
  font-size: 0.8rem;
  font-weight: 500;
}

.stock {
  background: #68d391;
  color: #1a202c;
  padding: 4px 10px;
  border-radius: 16px;
  font-size: 0.8rem;
  font-weight: 500;
}

.price-section {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
}

.price {
  font-size: 2rem;
  font-weight: 700;
  color: #63b3ed;
  margin: 0;
}

.price-label {
  color: #a0aec0;
  font-size: 0.8rem;
  margin-top: 4px;
}

.purchase-form {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.form-section {
  background: #4a5568;
  padding: 20px;
  border-radius: 8px;
  border: 1px solid #2d3748;
}

.form-section h3 {
  margin: 0 0 16px 0;
  color: white;
  font-size: 1.1rem;
  font-weight: 600;
}

.form-group {
  margin-bottom: 16px;
}

.form-group:last-child {
  margin-bottom: 0;
}

.form-group label {
  display: block;
  margin-bottom: 6px;
  font-weight: 600;
  color: #63b3ed;
  font-size: 0.9rem;
}

.form-input,
.form-textarea,
.form-select {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #4a5568;
  border-radius: 6px;
  font-size: 0.9rem;
  transition: all 0.3s ease;
  background: #2d3748;
  color: white;
  box-sizing: border-box;
}

.form-input:focus,
.form-textarea:focus,
.form-select:focus {
  outline: none;
  border-color: #63b3ed;
  box-shadow: 0 0 0 2px rgba(99, 179, 237, 0.1);
}

.form-textarea {
  resize: vertical;
  min-height: 80px;
}

.form-input::placeholder,
.form-textarea::placeholder {
  color: #a0aec0;
}

.form-select option {
  background: #2d3748;
  color: white;
}

.form-help {
  display: block;
  margin-top: 4px;
  color: #a0aec0;
  font-size: 0.8rem;
}

.purchase-summary {
  background: #4a5568;
  color: white;
  padding: 20px;
  border-radius: 8px;
  border: 1px solid #2d3748;
}

.purchase-summary h3 {
  margin: 0 0 16px 0;
  font-size: 1.1rem;
  font-weight: 600;
}

.summary-items {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.summary-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 0.9rem;
}

.summary-item.total {
  font-size: 1.1rem;
  font-weight: 600;
  border-top: 1px solid rgba(255, 255, 255, 0.3);
  padding-top: 10px;
  margin-top: 10px;
}

.form-actions {
  display: flex;
  gap: 16px;
  justify-content: flex-end;
  margin-top: 16px;
}

.btn-cancel {
  background: #4a5568;
  color: white;
  border: none;
  padding: 12px 24px;
  border-radius: 8px;
  font-size: 0.9rem;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.3s;
}

.btn-cancel:hover {
  background: #2d3748;
}

.btn-confirm {
  background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
  color: white;
  border: none;
  padding: 12px 24px;
  border-radius: 8px;
  font-size: 0.9rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-confirm:hover:not(:disabled) {
  background: linear-gradient(135deg, #218838 0%, #1ea085 100%);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(40, 167, 69, 0.3);
}

.btn-confirm:disabled {
  background: #4a5568;
  cursor: not-allowed;
  opacity: 0.6;
  transform: none;
}

@media (max-width: 768px) {
  .purchase-page {
    padding: 10px;
  }
  
  .purchase-content {
    padding: 20px;
    max-height: calc(100vh - 150px);
  }
  
  .product-summary {
    flex-direction: column;
    text-align: center;
  }
  
  .product-image img {
    width: 100px;
    height: 100px;
  }
  
  .form-actions {
    flex-direction: column;
  }
  
  .purchase-header {
    flex-direction: column;
    gap: 12px;
    text-align: center;
  }
  
  .purchase-header h1 {
    font-size: 1.5rem;
  }
}
</style>
