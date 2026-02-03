<template>
  <div class="max-w-3xl mx-auto">
    <!-- Page Header -->
    <div class="mb-6">
      <h1 class="text-xl font-semibold text-slate-900">My Profile</h1>
      <p class="text-sm text-slate-500">View and update your account information</p>
    </div>

    <!-- Loading -->
    <div
      v-if="loading"
      class="rounded-2xl border border-blue-200 bg-white p-6 text-center text-slate-600"
    >
      Loading profile...
    </div>

    <!-- Not Logged In -->
    <div
      v-else-if="!user"
      class="rounded-2xl border border-red-200 bg-red-50 p-6 text-center text-red-700"
    >
      You are not logged in.
    </div>

    <!-- Profile Card -->
    <div
      v-else
      class="rounded-2xl border border-blue-200 bg-white shadow-sm p-6"
    >
      <!-- Avatar / header -->
      <div class="flex items-center gap-4 mb-6">
        <div
          class="h-16 w-16 rounded-full bg-blue-100 flex items-center justify-center text-blue-700 text-xl font-bold"
        >
          {{ initials }}
        </div>
        <div class="min-w-0">
          <h2 class="text-lg font-semibold text-slate-900 truncate">
            {{ user.username }}
          </h2>
          <p class="text-sm text-slate-500 truncate">{{ user.email || "-" }}</p>
        </div>
      </div>

      <!-- Profile update -->
      <form
        class="grid grid-cols-1 md:grid-cols-2 gap-4"
        @submit.prevent="saveProfile"
      >
        <!-- Username -->
        <div class="rounded-xl border border-blue-200 p-4">
          <p class="text-xs text-slate-500 mb-1">Username</p>
          <input
            v-model.trim="edit.username"
            class="w-full rounded-lg border border-blue-200 px-3 py-2 text-sm outline-none focus:ring-2 focus:ring-blue-300"
            type="text"
            required
          />
        </div>

        <!-- Email -->
        <div class="rounded-xl border border-blue-200 p-4">
          <p class="text-xs text-slate-500 mb-1">Email</p>
          <input
            v-model.trim="edit.email"
            class="w-full rounded-lg border border-blue-200 px-3 py-2 text-sm outline-none focus:ring-2 focus:ring-blue-300"
            type="email"
            placeholder="name@example.com"
          />
        </div>

        <!-- <div class="rounded-xl border border-blue-200 p-4">
          <p class="text-xs text-slate-500 mb-1">User ID</p>
          <p class="text-sm font-medium text-slate-900">{{ user.id }}</p>
        </div>

      
        <div class="rounded-xl border border-blue-200 p-4">
          <p class="text-xs text-slate-500 mb-1">Status</p>
          <span
            class="inline-flex items-center rounded-full bg-green-50 border border-green-200 px-2.5 py-1 text-xs font-medium text-green-700"
          >
            Active
          </span>
        </div> -->

        <!-- Action row -->
        <div class="md:col-span-2 flex flex-wrap items-center gap-3 mt-2">
          <button
            type="submit"
            :disabled="savingProfile"
            class="rounded-xl bg-primary px-4 py-2 text-sm font-medium text-white hover:bg-primary-dark transition disabled:opacity-60"
          >
            <span v-if="!savingProfile">Save Profile</span>
            <span v-else>Saving...</span>
          </button>

          <button
            type="button"
            class="rounded-xl border border-blue-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-blue-50 transition"
            @click="resetEdit"
          >
            Reset
          </button>

          <button
            type="button"
            class="rounded-xl border border-blue-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-blue-50 transition"
            @click="refreshProfile"
          >
            Refresh
          </button>
        </div>
      </form>

      <!-- Password change section -->
      <div class="mt-6 rounded-2xl border border-blue-200 bg-blue-50 p-4">
        <p class="text-sm font-semibold text-slate-900">Change Password</p>

        <div
          v-if="pwdError"
          class="mt-3 rounded-xl bg-red-50 border border-red-200 px-3 py-2 text-sm text-red-700"
        >
          {{ pwdError }}
        </div>

        <div
          v-if="pwdSuccess"
          class="mt-3 rounded-xl bg-green-50 border border-green-200 px-3 py-2 text-sm text-green-700"
        >
          {{ pwdSuccess }}
        </div>

        <form
          class="mt-4 grid grid-cols-1 md:grid-cols-2 gap-4"
          @submit.prevent="savePassword"
        >
          <!-- Old password -->
          <div>
            <label class="block text-xs text-slate-600 mb-1">Old password</label>
            <div class="relative">
              <input
                v-model="pwd.old_password"
                :type="showOldPassword ? 'text' : 'password'"
                class="w-full rounded-lg border border-blue-200 px-3 py-2 pr-10 text-sm outline-none focus:ring-2 focus:ring-blue-300"
                required
              />
              <button
                type="button"
                @click="showOldPassword = !showOldPassword"
                class="absolute right-2 top-1/2 -translate-y-1/2 text-slate-500 hover:text-primary"
              >
                <Eye v-if="!showOldPassword" class="h-5 w-5" />
                <EyeOff v-else class="h-5 w-5" />
              </button>
            </div>
          </div>

          <!-- New password -->
          <div>
            <label class="block text-xs text-slate-600 mb-1">New password</label>
            <div class="relative">
              <input
                v-model="pwd.new_password"
                :type="showNewPassword ? 'text' : 'password'"
                class="w-full rounded-lg border border-blue-200 px-3 py-2 pr-10 text-sm outline-none focus:ring-2 focus:ring-blue-300"
                required
                minlength="6"
              />
              <button
                type="button"
                @click="showNewPassword = !showNewPassword"
                class="absolute right-2 top-1/2 -translate-y-1/2 text-slate-500 hover:text-primary"
              >
                <Eye v-if="!showNewPassword" class="h-5 w-5" />
                <EyeOff v-else class="h-5 w-5" />
              </button>
            </div>
            <p class="mt-1 text-[11px] text-slate-500">Minimum 6 characters.</p>
          </div>

          <div class="md:col-span-2">
            <button
              type="submit"
              :disabled="savingPassword"
              class="rounded-xl border border-blue-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-blue-50 transition disabled:opacity-60"
            >
              <span v-if="!savingPassword">Update Password</span>
              <span v-else>Updating...</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted, reactive } from "vue";
import { authApi } from "../services/auth";
import { Eye, EyeOff } from "lucide-vue-next";

export default {
  setup() {
    const user = ref(null);
    const loading = ref(true);

    const savingProfile = ref(false);
    const savingPassword = ref(false);

    const pwdError = ref("");
    const pwdSuccess = ref("");

    const edit = reactive({
      username: "",
      email: "",
    });

    const pwd = reactive({
      old_password: "",
      new_password: "",
    });

    const showOldPassword = ref(false);
    const showNewPassword = ref(false);

    const initials = computed(() => {
      if (!user.value?.username) return "?";
      return user.value.username
        .split(" ")
        .map((n) => n[0])
        .join("")
        .toUpperCase();
    });

    const loadProfile = async () => {
      loading.value = true;
      try {
        const res = await authApi.me();
        user.value = res.data;

        edit.username = user.value?.username || "";
        edit.email = user.value?.email || "";
      } catch (err) {
        user.value = null;
      } finally {
        loading.value = false;
      }
    };

    const resetEdit = () => {
      if (!user.value) return;
      edit.username = user.value.username || "";
      edit.email = user.value.email || "";
    };

    const refreshProfile = () => loadProfile();

    const saveProfile = async () => {
      savingProfile.value = true;
      try {
        const res = await authApi.updateProfile({
          username: edit.username,
          email: edit.email,
        });

        // backend returns { message, user }
        user.value = res.data.user;
        resetEdit();
      } catch (err) {
        alert(err.response?.data?.error || "Failed to update profile");
      } finally {
        savingProfile.value = false;
      }
    };

    const savePassword = async () => {
      pwdError.value = "";
      pwdSuccess.value = "";
      savingPassword.value = true;

      try {
        const res = await authApi.changePassword({
          old_password: pwd.old_password,
          new_password: pwd.new_password,
        });

        pwdSuccess.value = res.data?.message || "Password changed successfully";
        pwd.old_password = "";
        pwd.new_password = "";
        showOldPassword.value = false;
        showNewPassword.value = false;
      } catch (err) {
        pwdError.value = err.response?.data?.error || "Failed to update password";
      } finally {
        savingPassword.value = false;
      }
    };

    onMounted(loadProfile);

    return {
      user,
      loading,
      initials,

      edit,
      pwd,

      savingProfile,
      savingPassword,

      pwdError,
      pwdSuccess,

      resetEdit,
      refreshProfile,
      saveProfile,
      savePassword,

      showOldPassword,
      showNewPassword,

      Eye,
      EyeOff,
    };
  },
};
</script>

<style scoped></style>
