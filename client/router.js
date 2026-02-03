import { createRouter, createWebHistory } from "vue-router";
import Dashboard from "./src/pages/Dashboard.vue";
import User from "./src/pages/User.vue";
import Forwarder from "./src/pages/Forwarder.vue";
import ForwarderCargoReceipt from "./src/pages/ForwarderCargoReceipt.vue";
import Dsvforwarder from "./src/pages/Dsvforwarder.vue";
import HomePage from "./src/pages/HomePage.vue";
import Login from "./src/pages/Login.vue";
import Profile from "./src/pages/Profile.vue";
import { requireAuth } from "./src/helper/auth_state";


const routes = [
  // direct to dashboard
  {
    path: "/",
    component: HomePage,
    meta: { title: "Home", requiresAuth: true },
    children: [
      { path: "", redirect: "/dashboard" },
      {
        path: "dashboard",
        name: "Dashboard",
        component: Dashboard,
        meta: { title: "Dashboard" },
      },
      {
        path: "user",
        name: "User",
        component: User,
        meta: { title: "Users" },
      },
      {
        path: "forwarder",
        name: "Forwarder",
        component: Forwarder,
        meta: { title: "Forwarder" },
      },
      {
        path: "forwarder-cargo-receipt",
        name: "ForwarderCargoReceipt",
        component: ForwarderCargoReceipt,
        meta: { title: "FCR" },
      },
      {
        path: "dsvforwarder",
        name: "Dsvforwarder",
        component: Dsvforwarder,
        meta: { title: "DSV Forwarder" },
      },
      {
        path: "profile",
        name: "Profile",
        component: Profile,
        meta: { title: "Profile" },
      },
    ],
  },
  {
    path: "/login",
    name: "Login",
    component: Login,
    meta: { title: "Login" },
  },
];

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
});

router.beforeEach(async (to, from, next) => {
  // Set document title
  document.title = to.meta?.title ? `${to.meta.title} | FCR` : "FCR";

  const isLoginPage = to.path === "/login";
  const needsAuth = to.matched.some((r) => r.meta?.requiresAuth);

  // If route doesn't need auth, allow
  if (!needsAuth) return next();

  // If user is going to login page, allow
  if (isLoginPage) return next();

  try {
    await requireAuth(); // ✅ check session by calling /auth/me/
    return next();
  } catch (e) {
    // Not logged in → redirect to login and keep return url
    return next({
      path: "/login",
      query: { redirect: to.fullPath },
    });
  }
});

export default router;
