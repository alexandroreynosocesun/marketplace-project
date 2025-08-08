import { createRouter, createWebHistory } from 'vue-router'
import Login from '../components/Login.vue'
import ChatBot from '../components/ChatBot.vue'
import ProductForm from '../components/ProductForm.vue'
import ProductManager from '../components/ProductManager.vue'
import Purchase from '../views/Purchase.vue'

const routes = [
  {
    path: '/',
    redirect: '/login'
  },
  {
    path: '/login',
    name: 'login',
    component: Login,
    meta: { requiresAuth: false }
  },
  {
    path: '/chat',
    name: 'chat',
    component: ChatBot,
    meta: { requiresAuth: true }
  },
  {
    path: '/productos/nuevo',
    name: 'AddProduct',
    component: ProductForm,
    meta: { requiresAuth: true }
  },
  {
    path: '/productos/:id/editar',
    name: 'EditProduct',
    component: ProductForm,
    props: true,
    meta: { requiresAuth: true }
  },
  {
    path: '/mis-productos',
    name: 'MyProductsList',
    component: ProductManager,
    meta: { requiresAuth: true }
  },
  {
    path: '/purchase',
    name: 'Purchase',
    component: Purchase,
    meta: { requiresAuth: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// Guardia de navegación para autenticación
router.beforeEach((to, from, next) => {
  const isAuthenticated = localStorage.getItem('access_token')
  console.log('Estado de autenticación:', !!isAuthenticated)
  console.log('Ruta destino:', to.path)
  
  // Si la ruta es la raíz ('/'), redirigir al login
  if (to.path === '/') {
    console.log('Redirigiendo a login desde raíz')
    next({ name: 'login' })
    return
  }

  // Si requiere autenticación y no está autenticado
  if (to.meta.requiresAuth && !isAuthenticated) {
    console.log('Redirigiendo a login: ruta protegida')
    next({ name: 'login' })
    return
  }

  // Si va al login y está autenticado
  if (to.name === 'login' && isAuthenticated) {
    console.log('Redirigiendo a chat: ya autenticado')
    next({ name: 'chat' })
    return
  }

  console.log('Navegación permitida')
  next()
})

export default router
