import { createRouter, createWebHistory } from 'vue-router';
import { useAuthStore } from '../stores/auth';

import HomeView from '../views/HomeView.vue';
import InquireView from '../views/InquireView.vue';
import ApplyView from '../views/ApplyView.vue';
import PortalView from '../views/PortalView.vue';
import LoginView from '../views/LoginView.vue';

import DashboardView from '../views/staff/DashboardView.vue';

const routes = [
  { path: '/', name: 'home', component: HomeView },
  { path: '/inquire', name: 'inquire', component: InquireView },
  { path: '/apply', name: 'apply', component: ApplyView, meta: { blockAuthenticatedApplicant: true } },
  { path: '/portal', name: 'portal', component: PortalView, meta: { requiresAuth: true } },
  { path: '/login', name: 'login', component: LoginView, meta: { guestOnly: true } },
  { path: '/register', redirect: '/apply' },
  
  // Staff IMS (Single-page workspace with modular sidebar components)
  { path: '/staff', name: 'staff-dashboard', component: DashboardView, meta: { requiresStaff: true } },
  { path: '/staff/:pathMatch(.*)*', redirect: '/staff' },
  
  // Catch-all
  { path: '/:pathMatch(.*)*', redirect: '/' }
];

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) return savedPosition;
    return { top: 0 };
  }
});

router.beforeEach((to, from, next) => {
  const authStore = useAuthStore();

  // Only one account can be logged in at the same time
  if (to.meta.guestOnly && authStore.isAuthenticated) {
    return next({ name: authStore.isStaff ? 'staff-dashboard' : 'portal' });
  }

  // Logged-in applicants cannot start a new application; route back to their dashboard
  if (to.meta.blockAuthenticatedApplicant && authStore.isAuthenticated && authStore.isApplicant) {
    return next({ name: 'portal' });
  }

  if (to.meta.requiresStaff) {
    if (!authStore.isAuthenticated) {
      return next({ name: 'login' });
    }
    if (!authStore.isStaff) {
      return next({ name: 'portal' });
    }
  }

  if (to.meta.requiresAuth) {
    if (!authStore.isAuthenticated) {
      return next({ name: 'login' });
    }
    if (authStore.isStaff) {
      return next({ name: 'staff-dashboard' });
    }
  }

  next();
});

export default router;
