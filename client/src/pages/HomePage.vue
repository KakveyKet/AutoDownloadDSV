<template>
  <div class="min-h-screen bg-primary-soft">
    <div class="flex">
      <!-- Sidebar -->
      <aside class="sticky top-0 h-screen w-72 shrink-0 border-r border-blue-200 bg-white">
        <!-- Brand -->
        <div class="flex items-center gap-3 px-5 py-5 border-b border-blue-200">
          <div class="h-10 w-10 rounded-xl bg-primary flex items-center justify-center text-white font-bold">
            FCR
          </div>
          <div class="min-w-0">
            <p class="text-xs text-slate-500 leading-none">Forwarder Cargo Receipt</p>
            <p class="text-sm font-semibold text-slate-900 leading-none truncate">
              RPA
            </p>
          </div>
        </div>

        <!-- Nav -->
        <nav class="px-3 py-4">
          <p class="px-3 pb-2 text-[11px] font-semibold tracking-wider text-slate-500">
            MAIN
          </p>

          <RouterLink v-for="item in navItems" :key="item.key" :to="item.path" class="group block w-full">
            <div class="flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm transition" :class="isActive(item.path)
              ? 'bg-blue-50 text-primary border border-blue-200'
              : 'text-slate-700 hover:bg-blue-50/60'
              ">
              <component :is="item.icon" class="h-5 w-5 shrink-0" :class="isActive(item.path)
                ? 'text-primary'
                : 'text-slate-500 group-hover:text-primary'
                " />
              <span class="font-medium">{{ item.label }}</span>
            </div>
          </RouterLink>

          <!-- Divider -->
          <div class="my-4 border-t border-blue-200"></div>
        </nav>
      </aside>

      <!-- Main content area -->
      <div class="flex-1 min-w-0">
        <!-- Topbar -->
        <header class="sticky top-0 z-10 border-b border-blue-200 bg-white/90 backdrop-blur">
          <div class="flex h-16 items-center justify-between px-4 sm:px-6">
            <div class="min-w-0">
              <h1 class="text-base font-semibold text-slate-900 truncate">
                {{ pageTitle }}
              </h1>
              <!-- <p class="text-xs text-slate-500 truncate">
                Manage users, forwarders, FRC, and invoices
              </p> -->
            </div>

            <div class="flex items-center gap-3">
              <!-- Profile Card -->
              <router-link to="/profile"
                class="group flex items-center gap-3 rounded-full border border-blue-200 bg-white px-3 py-1.5 shadow-sm hover:shadow-md hover:border-blue-300 hover:bg-blue-50 transition-all duration-200">
                <!-- Avatar -->
                <div
                  class="h-9 w-9 rounded-full bg-gradient-to-br from-blue-500 to-blue-700 flex items-center justify-center text-white text-sm font-bold ring-2 ring-white group-hover:ring-blue-200 transition">
                  <span v-if="!loadingUser">
                    {{ initials }}
                  </span>
                  <UserIcon v-else class="h-4 w-4 text-white" />
                </div>

                <!-- Info -->
                <div class="hidden sm:block leading-tight max-w-[140px]">
                  <p class="text-sm font-semibold text-slate-900 truncate group-hover:text-primary transition">
                    {{ loadingUser ? "Loading..." : (currentUser?.username || "Profile") }}
                  </p>
                  <p class="text-[11px] text-slate-500 truncate">
                    {{ loadingUser ? "" : (currentUser?.email || "Operator") }}
                  </p>
                </div>
              </router-link>

              <!-- Divider -->
              <div class="hidden sm:block h-8 w-px bg-blue-200/60"></div>

              <!-- Logout Button -->
              <button type="button" @click="onLogout"
                class="group flex items-center gap-2 rounded-full bg-gradient-to-r from-blue-600 to-blue-700 px-4 py-2 text-sm font-medium text-white shadow-sm hover:shadow-md hover:from-blue-700 hover:to-blue-800 active:scale-95 transition-all duration-200">
                <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor"
                  stroke-width="2" stroke-linecap="round" stroke-linejoin="round"
                  class="h-4 w-4 opacity-90 group-hover:opacity-100">
                  <path d="M11 20H2" />
                  <path
                    d="M11 4.562v16.157a1 1 0 0 0 1.242.97L19 20V5.562a2 2 0 0 0-1.515-1.94l-4-1A2 2 0 0 0 11 4.561z" />
                  <path d="M11 4H8a2 2 0 0 0-2 2v14" />
                  <path d="M14 12h.01" />
                  <path d="M22 20h-3" />
                </svg>

                <span class="hidden sm:inline">Logout</span>
              </button>
            </div>

          </div>
        </header>

        <!-- Content -->
        <main class="px-4 sm:px-6 py-6 ">
          <!-- Router View -->
          <RouterView class="animate-fade-up animate-duration-200 animate-ease-linear" />
        </main>
      </div>
    </div>
  </div>
</template>

<script>
import { computed, ref, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import { authApi } from "../services/auth";
// Lucide icons
import {
  LayoutDashboard,
  Users,
  Truck,
  FileText,
  Receipt,
  LogOut,
  User as UserIcon,
} from "lucide-vue-next";

export default {
  setup() {
    const route = useRoute();
    const router = useRouter();

    const currentUser = ref(null);
    const loadingUser = ref(true);

    // Sidebar routes
    const navItems = ref([
      { key: "dashboard", label: "Dashboard", path: "/dashboard", icon: LayoutDashboard },
      { key: "users", label: "Users", path: "/user", icon: Users },
      { key: "forwarder", label: "Forwarder", path: "/forwarder", icon: Truck },
      { key: "fcr", label: "Forwarder Cargo Receipt", path: "/forwarder-cargo-receipt", icon: FileText },
      { key: "dsvforwarder", label: "DSV Forwarder", path: "/dsvforwarder", icon: Receipt },
    ]);

    const pageTitle = computed(() => route.meta?.title || "Dashboard");

    const isActive = (path) => route.path === path || route.path.startsWith(path + "/");

    const initials = computed(() => {
      const name = currentUser.value?.username || "";
      if (!name) return "U";
      return name
        .split(" ")
        .filter(Boolean)
        .map((s) => s[0])
        .join("")
        .slice(0, 2)
        .toUpperCase();
    });

    const loadMe = async () => {
      loadingUser.value = true;
      try {
        const res = await authApi.me(); // GET /api/auth/me/
        currentUser.value = res.data;

        // optional: keep in localStorage for quick display
        localStorage.setItem("user", JSON.stringify(res.data));
        localStorage.setItem("isLoggedIn", "true");
      } catch (e) {
        currentUser.value = null;
        localStorage.removeItem("user");
        localStorage.removeItem("isLoggedIn");

        // redirect if not logged in
        router.push("/login");
      } finally {
        loadingUser.value = false;
      }
    };

    const onLogout = async () => {
      try {
        await authApi.logout(); // POST /api/auth/logout/
      } catch (e) {
        // ignore logout errors
      } finally {
        currentUser.value = null;
        localStorage.removeItem("user");
        localStorage.removeItem("isLoggedIn");
        router.push("/login");
      }
    };

    onMounted(() => {
      loadMe();
    });

    return {
      navItems,
      pageTitle,
      isActive,

      currentUser,
      loadingUser,
      initials,

      onLogout,

      UserIcon,
      LogOut,
    };
  },
};
</script>


<style lang="scss" scoped></style>
