<template>
  <div class="product-form-page">
    <div class="form-container">
      <div class="form-header">
        <button @click="goBack" class="back-btn">← Volver</button>
        <h2>{{ isEditing ? 'Editar Producto' : 'Agregar Nuevo Producto' }}</h2>
      </div>
      
      <form @submit.prevent="handleSubmit" class="product-form">
        <div class="form-group">
          <label>Nombre</label>
          <input v-model="form.nombre" type="text" required />
        </div>
        <div class="form-group">
          <label>Categoría</label>
          <select v-model="form.categoria" required>
            <option value="">Selecciona una categoría</option>
            <option v-for="category in categories" :key="category" :value="category">
              {{ category }}
            </option>
          </select>
        </div>
        <div class="form-group">
          <label>Precio</label>
          <input v-model.number="form.precio" type="number" min="0" step="0.01" required />
        </div>
        <div class="form-group">
          <label>Descripción</label>
          <textarea v-model="form.descripcion" required></textarea>
        </div>
        <div class="form-group">
          <label>Stock</label>
          <input v-model.number="form.stock" type="number" min="0" required />
        </div>
        <div class="form-group">
          <label>Imagen del producto</label>
          <div class="image-upload-container">
            <input 
              ref="fileInput"
              type="file" 
              accept="image/*" 
              @change="handleImageUpload" 
              class="file-input"
            />
            <button type="button" @click="$refs.fileInput.click()" class="upload-btn">
              📁 Seleccionar imagen
            </button>
            <div v-if="form.imagen" class="image-preview">
              <img :src="form.imagen" alt="Preview" />
              <button type="button" @click="removeImage" class="remove-btn">❌</button>
            </div>
            <p class="upload-hint">Solo puedes seleccionar una imagen en el demo. Máximo 1.5MB.</p>
          </div>
        </div>
        <div class="form-actions">
          <button type="submit" class="btn-primary">{{ isEditing ? 'Guardar Cambios' : 'Agregar Producto' }}</button>
          <button type="button" @click="goBack" class="btn-cancel">Cancelar</button>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()

const fileInput = ref(null)

const categories = [
  'Electrónica',
  'Ropa y Accesorios',
  'Hogar y Jardín',
  'Deportes y Aire Libre',
  'Libros y Entretenimiento',
  'Salud y Belleza',
  'Juguetes y Juegos',
  'Automotriz',
  'Alimentos y Bebidas',
  'Arte y Manualidades',
  'Mascotas',
  'Otros'
]

const form = ref({
  nombre: '',
  categoria: '',
  precio: 0,
  descripcion: '',
  stock: 0,
  imagen: ''
})

const isEditing = computed(() => {
  return route.params.id !== undefined
})

onMounted(() => {
  if (isEditing.value) {
    loadProduct()
  }
})

const loadProduct = () => {
  const storedProducts = JSON.parse(localStorage.getItem('products') || '[]')
  const product = storedProducts.find(p => p._id === route.params.id)
  
  if (product) {
    form.value = { ...product, imagen: product.imagen || '' }
  }
}

const handleImageUpload = (event) => {
  const file = event.target.files[0]
  if (file && file.type.startsWith('image/')) {
    // Validar tamaño del archivo (máximo 1.5MB)
    if (file.size > 1.5 * 1024 * 1024) {
      alert('La imagen es demasiado grande. Por favor selecciona una imagen menor a 1.5MB.')
      event.target.value = ''
      return
    }
    
    const reader = new FileReader()
    reader.onload = (e) => {
      form.value.imagen = e.target.result
    }
    reader.readAsDataURL(file)
  }
  // Limpiar el input para permitir seleccionar el mismo archivo
  event.target.value = ''
}

const removeImage = () => {
  form.value.imagen = ''
  if (fileInput.value) {
    fileInput.value.value = ''
  }
}

const handleSubmit = async () => {
  try {
    const currentUser = JSON.parse(localStorage.getItem('user') || '{}')
    const token = localStorage.getItem('access_token')
    
    if (!token) {
      console.error('No hay token de acceso')
      router.push('/login')
      return
    }

    const productData = {
      ...form.value,
      vendedor: currentUser.id
    }

    const headers = {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`
    }

    if (isEditing.value) {
      // Editar producto existente
      const response = await fetch(`http://localhost:5000/productos/${route.params.id}`, {
        method: 'PUT',
        headers,
        body: JSON.stringify(productData)
      })

      const data = await response.json()
      if (!data.success) {
        throw new Error(data.error || 'Error al actualizar el producto')
      }
    } else {
      // Agregar nuevo producto
      const response = await fetch('http://localhost:5000/productos', {
        method: 'POST',
        headers,
        body: JSON.stringify(productData)
      })

      const data = await response.json()
      if (!data.success) {
        throw new Error(data.error || 'Error al crear el producto')
      }
    }

    router.push('/mis-productos')
  } catch (error) {
    console.error('Error:', error)
    alert(error.message)
  }
}

const goBack = () => {
  router.push('/mis-productos')
}
</script>

<style scoped>
.product-form-page {
  min-height: 100vh;
  background: #2d3748;
  padding: 20px;
  display: flex;
  justify-content: center;
  align-items: flex-start;
  overflow-y: auto;
}

.form-container {
  background: #1a202c;
  border-radius: 16px;
  padding: 40px;
  width: 100%;
  max-width: 600px;
  box-shadow: 0 8px 32px rgba(0,0,0,0.4);
  max-height: 90vh;
  overflow-y: auto;
}

.form-header {
  display: flex;
  align-items: center;
  gap: 20px;
  margin-bottom: 30px;
  padding-bottom: 20px;
  border-bottom: 1px solid #4a5568;
}

.back-btn {
  background: #4a5568;
  color: white;
  border: none;
  border-radius: 8px;
  padding: 10px 16px;
  cursor: pointer;
  font-size: 1rem;
  transition: background 0.3s;
}

.back-btn:hover {
  background: #2d3748;
}

.form-header h2 {
  color: white;
  margin: 0;
  font-size: 1.8rem;
}

.product-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.form-group label {
  font-weight: 600;
  color: white;
  font-size: 0.95rem;
}

.form-group input,
.form-group textarea,
.form-group select {
  width: 100%;
  padding: 12px 16px;
  border-radius: 8px;
  border: 1.5px solid #4a5568;
  background: #2d3748;
  color: white;
  font-size: 1rem;
  transition: border-color 0.3s;
}

.form-group input:focus,
.form-group textarea:focus,
.form-group select:focus {
  outline: none;
  border-color: #63b3ed;
}

.form-group textarea {
  min-height: 80px;
  resize: vertical;
}

.form-group select {
  cursor: pointer;
}

.form-group select option {
  background: #2d3748;
  color: white;
  padding: 8px;
}

.image-upload-container {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.file-input {
  display: none;
}

.upload-btn {
  background: #4a5568;
  color: white;
  border: 1px solid #4a5568;
  border-radius: 8px;
  padding: 12px 16px;
  cursor: pointer;
  font-size: 1rem;
  transition: all 0.3s;
  text-align: center;
}

.upload-btn:hover {
  background: #2d3748;
  border-color: #63b3ed;
}

.upload-hint {
  color: #a0aec0;
  font-size: 0.85rem;
  margin: 0;
  text-align: center;
}

.image-preview {
  position: relative;
  display: inline-block;
  max-width: 200px;
}

.image-preview img {
  width: 100%;
  height: 150px;
  object-fit: cover;
  border-radius: 8px;
  border: 2px solid #4a5568;
}

.remove-btn {
  position: absolute;
  top: -8px;
  right: -8px;
  background: #e53e3e;
  color: white;
  border: none;
  border-radius: 50%;
  width: 24px;
  height: 24px;
  cursor: pointer;
  font-size: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 10;
}

.remove-btn:hover {
  background: #c53030;
}

.form-actions {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #4a5568;
}

.btn-primary {
  background: #63b3ed;
  color: white;
  border: none;
  border-radius: 8px;
  padding: 12px 20px;
  cursor: pointer;
  font-size: 1rem;
  font-weight: 600;
  transition: background 0.3s;
}

.btn-cancel {
  background: #4a5568;
  color: white;
  border: none;
  border-radius: 8px;
  padding: 12px 20px;
  cursor: pointer;
  font-size: 1rem;
  transition: background 0.3s;
}

.btn-primary:hover {
  background: #4299e1;
}

.btn-cancel:hover {
  background: #2d3748;
}

/* Responsive */
@media (max-width: 768px) {
  .form-container {
    padding: 20px;
    margin: 10px;
  }
  
  .form-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }
  
  .form-actions {
    flex-direction: column;
  }
}
</style>
