import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      redirect: '/login'
    },
    {
      path: '/manager',
      component: import('../views/Manager.vue'),
      children: [
        { path: 'home', component: import('../views/Home.vue') },
        { path: 'history', component: import('../views/History.vue') },
        { path: 'my', component: import('../views/MyInvoices.vue') },
        { path: 'create', component: import('../views/CreateInvoice.vue') },
        { path: 'verify', component: import('../views/VerifyInvoice.vue') },
        { path: 'send', component: import('../views/SendInvoice.vue') },
        { path: 'userinfo', component: () => import('../views/UserInfo.vue') }
      ]
    },
    {
      path: '/about',
      component: import('../views/About.vue')
    },
    {
      path: '/notFound',
      component: import('../views/404.vue')
    },
    {
      path: '/:pathMatch(.*)',
      redirect: '/notFound'
    },
    {
      path: '/login',
      component: () => import('../views/Login.vue')
    },
    {
      path: '/signup',
      component: () => import('../views/Signup.vue')
    }
    
  ]
})

export default router
