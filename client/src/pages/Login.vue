<template>
  <div
    class="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50 px-4">
    <!-- Card -->
    <div class="relative w-full max-w-md rounded-3xl bg-white/90 backdrop-blur border border-blue-200 shadow-xl p-8">
      <!-- Glow -->
      <div class="absolute -top-20 -right-20 h-40 w-40 rounded-full bg-primary/20 blur-3xl"></div>

      <!-- Logo -->
      <div class="relative text-center mb-8">
        <div
          class="mx-auto h-14 w-14 rounded-2xl bg-primary flex items-center justify-center text-white font-bold text-xl shadow-md">
          FCR
        </div>

        <h1 class="mt-4 text-2xl font-semibold text-slate-900">
          Forwarder System
        </h1>

        <p class="text-sm text-slate-500 mt-1">
          Welcome back — sign in to continue
        </p>
      </div>

      <!-- Error -->
      <div v-if="error"
        class="mb-5 rounded-xl bg-red-50 border border-red-200 px-3 py-2 text-sm text-red-700 text-center">
        {{ error }}
      </div>

      <!-- Form -->
      <form @submit.prevent="handleLogin" class="space-y-5">

        <!-- Username -->
        <div>
          <label class="block text-xs font-medium text-slate-600 mb-1">
            Username
          </label>

          <input v-model.trim="form.username" type="text" required autocomplete="username"
            placeholder="Enter your username" class="w-full rounded-xl border border-slate-200 px-4 py-2.5 text-sm outline-none transition
                   focus:border-primary focus:ring-2 focus:ring-primary/20" />
        </div>

        <!-- Password -->
        <div>
          <label class="block text-xs font-medium text-slate-600 mb-1">
            Password
          </label>

          <div class="relative">
            <input v-model="form.password" :type="showPassword ? 'text' : 'password'" required
              autocomplete="current-password" placeholder="Enter your password" class="w-full rounded-xl border border-slate-200 px-4 py-2.5 pr-11 text-sm outline-none transition
                     focus:border-primary focus:ring-2 focus:ring-primary/20" />

            <button type="button" @click="togglePassword"
              class="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-primary transition"
              aria-label="Toggle password">
              <Eye v-if="!showPassword" class="h-5 w-5" />
              <EyeOff v-else class="h-5 w-5" />
            </button>
          </div>
        </div>

        <!-- Submit -->
        <button type="submit" :disabled="loading" class="relative w-full overflow-hidden rounded-xl bg-primary py-3 text-sm font-semibold text-white
                 shadow-md transition hover:shadow-lg hover:bg-primary-dark
                 disabled:opacity-60 disabled:cursor-not-allowed">
          <span v-if="!loading">Sign In</span>
          <span v-else>Signing in...</span>
        </button>
      </form>

      <!-- Footer -->
      <div class="mt-8 border-t pt-4 text-center">
        <p class="text-xs text-slate-500">
          © {{ new Date().getFullYear() }} Forwarder Cargo System
        </p>
      </div>
    </div>
  </div>
</template>


<script>
import { reactive, ref, onMounted } from "vue";
import { useRouter, useRoute } from "vue-router";
import api from "../helper/api"; // ✅ your api instance
import { Eye, EyeOff } from "lucide-vue-next";

export default {
  setup() {
    const router = useRouter();
    const route = useRoute();

    const loading = ref(false);
    const error = ref("");
    const showPassword = ref(false);

    const form = reactive({
      username: "",
      password: "",
    });

    // Optional: if already logged in, skip login page
    onMounted(() => {
      if (localStorage.getItem("isLoggedIn") === "true") {
        router.push("/dashboard");
      }
    });

    const togglePassword = () => {
      showPassword.value = !showPassword.value;
    };

    const handleLogin = async () => {
      error.value = "";
      loading.value = true;

      try {
        const res = await api.post("auth/login/", {
          username: form.username,
          password: form.password,
        });

        // Save user locally (UI convenience)
        localStorage.setItem("user", JSON.stringify(res.data.user));
        localStorage.setItem("isLoggedIn", "true");

        const redirectTo = route.query.redirect || "/dashboard";
        router.push(redirectTo);
      } catch (err) {
        error.value = err.response?.data?.error || "Login failed. Please try again.";
      } finally {
        loading.value = false;
      }
    };

    return {
      form,
      loading,
      error,
      showPassword,
      togglePassword,
      handleLogin,
      Eye,
      EyeOff,
    };
  },
};
</script>

<style scoped></style>
