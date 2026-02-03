<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex flex-col gap-4 md:flex-row md:items-start md:justify-between">
      <div>
        <h2 class="text-lg font-semibold text-slate-900">Users</h2>
        <p class="text-sm text-slate-500">Manage system users (admin only).</p>
      </div>

      <div class="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-end">
        <!-- Search (same style as Forwarders) -->
        <div class="flex items-center gap-2">
          <input v-model.trim="q" @keyup.enter="search" type="text" placeholder="Search username/email..."
            class="w-72 max-w-full rounded-xl border border-blue-200 px-3 py-2 text-sm outline-none focus:ring-2 focus:ring-blue-300" />

          <button
            class="rounded-xl border border-blue-200 bg-white px-3 py-2 text-sm font-medium text-slate-700 hover:bg-blue-50 transition"
            @click="search">
            Search
          </button>

          <button v-if="q"
            class="rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50 transition"
            @click="clearSearch">
            Clear
          </button>
        </div>

        <!-- Actions -->
        <div class="flex gap-2">
          <button type="button"
            class="rounded-xl border border-blue-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-blue-50 transition"
            @click="refresh">
            Refresh
          </button>

          <button type="button"
            class="rounded-xl bg-primary px-4 py-2 text-sm font-medium text-white hover:bg-primary-dark transition"
            @click="openCreate">
            + New User
          </button>
        </div>
      </div>
    </div>

    <!-- Error -->
    <div v-if="error" class="rounded-xl bg-red-50 border border-red-200 px-3 py-2 text-sm text-red-700">
      {{ error }}
    </div>

    <!-- Users Table -->
    <div class="rounded-2xl border border-blue-200 bg-white p-6 shadow-sm">
      <h3 class="text-sm font-semibold text-slate-900">User List</h3>

      <div v-if="loading" class="mt-4 text-sm text-slate-600">Loading...</div>

      <div v-else class="mt-4 overflow-x-auto">
        <table class="w-full text-sm">
          <thead>
            <tr class="text-left text-slate-500">
              <th class="py-2">NO</th>
              <th class="py-2">Username</th>
              <th class="py-2">Email</th>
              <th class="py-2">Role</th>
              <th class="py-2">Created</th>
              <th class="py-2 text-right">Action</th>
            </tr>
          </thead>

          <tbody>
            <tr v-for="u in users" :key="u.id" class="border-t border-blue-100">
              <td class="py-2 font-medium">{{ u.id }}</td>

              <td class="py-2">
                <div class="flex items-center gap-2">
                  <div
                    class="h-8 w-8 rounded-full bg-blue-100 flex items-center justify-center text-blue-700 font-bold text-xs">
                    {{ initialsOf(u.username) }}
                  </div>
                  <span class="font-medium text-slate-900">{{ u.username }}</span>
                </div>
              </td>

              <td class="py-2 text-slate-700">{{ u.email || "-" }}</td>

              <td class="py-2">
                <span class="inline-flex items-center rounded-full border px-2.5 py-1 text-xs font-medium" :class="u.role === 'admin'
                    ? 'bg-purple-50 border-purple-200 text-purple-700'
                    : 'bg-slate-50 border-slate-200 text-slate-700'
                  ">
                  {{ u.role }}
                </span>
              </td>

              <td class="py-2 text-slate-600">{{ formatDate(u.date_joined) }}</td>

              <td class="py-2 text-right">
                <div class="inline-flex items-center gap-2">

                  <!-- Edit -->
                  <button
                    class="inline-flex items-center justify-center rounded-xl border border-blue-200 bg-white p-2 text-blue-700 hover:bg-blue-50 transition"
                    @click="openEdit(u)" title="Edit">
                    <!-- Lucide: edit -->
                    <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" viewBox="0 0 24 24" fill="none"
                      stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                      <path d="M12 20h9" />
                      <path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z" />
                    </svg>
                  </button>

                  <!-- Delete -->
                  <button
                    class="inline-flex items-center justify-center rounded-xl border border-red-200 bg-red-50 p-2 text-red-700 hover:bg-red-100 transition"
                    @click="confirmDelete(u)" title="Delete">
                    <!-- Lucide: trash -->
                    <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" viewBox="0 0 24 24" fill="none"
                      stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                      <path d="M3 6h18" />
                      <path d="M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2" />
                      <path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6" />
                      <path d="M10 11v6" />
                      <path d="M14 11v6" />
                    </svg>
                  </button>

                </div>
              </td>

            </tr>

            <tr v-if="users.length === 0">
              <td colspan="6" class="py-6 text-center text-slate-500">
                No users found.
              </td>
            </tr>
          </tbody>
        </table>

        <!-- Pagination (same card footer style) -->
        <div class="mt-4 flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
          <p class="text-xs text-slate-500">
            Page {{ page }} <span v-if="count !== null">• Total {{ count }}</span>
          </p>

          <div class="flex gap-2">
            <button
              class="rounded-xl border border-blue-200 bg-white px-3 py-2 text-xs font-medium text-slate-700 hover:bg-blue-50 transition disabled:opacity-50"
              :disabled="!prev" @click="go(prev)">
              Prev
            </button>

            <button
              class="rounded-xl border border-blue-200 bg-white px-3 py-2 text-xs font-medium text-slate-700 hover:bg-blue-50 transition disabled:opacity-50"
              :disabled="!next" @click="go(next)">
              Next
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Headless UI Modal -->
    <TransitionRoot as="template" :show="modalOpen">
      <Dialog as="div" class="relative z-50" @close="closeModal">
        <TransitionChild as="template" enter="ease-out duration-200" enter-from="opacity-0" enter-to="opacity-100"
          leave="ease-in duration-150" leave-from="opacity-100" leave-to="opacity-0">
          <div class="fixed inset-0 bg-slate-900/40" />
        </TransitionChild>

        <div class="fixed inset-0 overflow-y-auto">
          <div class="flex min-h-full items-center justify-center p-4">
            <TransitionChild as="template" enter="ease-out duration-200" enter-from="opacity-0 translate-y-2 scale-95"
              enter-to="opacity-100 translate-y-0 scale-100" leave="ease-in duration-150"
              leave-from="opacity-100 translate-y-0 scale-100" leave-to="opacity-0 translate-y-2 scale-95">
              <DialogPanel class="w-full max-w-lg rounded-2xl bg-white p-6 shadow-xl border border-blue-200">
                <DialogTitle class="text-base font-semibold text-slate-900">
                  {{ mode === "create" ? "Create User" : "Edit User" }}
                </DialogTitle>

                <p class="mt-1 text-sm text-slate-500">
                  {{ mode === "create" ? "Add a new user account." : "Update user account details." }}
                </p>

                <div v-if="formError"
                  class="mt-4 rounded-xl bg-red-50 border border-red-200 px-3 py-2 text-sm text-red-700">
                  {{ formError }}
                </div>

                <form class="mt-4 space-y-4" @submit.prevent="saveUser">
                  <!-- Username -->
                  <div>
                    <label class="block text-sm font-medium text-slate-700 mb-1">Username</label>
                    <input v-model.trim="form.username" type="text" required
                      class="w-full rounded-xl border border-blue-200 px-3 py-2 text-sm outline-none focus:ring-2 focus:ring-blue-300" />
                  </div>

                  <!-- Email -->
                  <div>
                    <label class="block text-sm font-medium text-slate-700 mb-1">Email</label>
                    <input v-model.trim="form.email" type="email"
                      class="w-full rounded-xl border border-blue-200 px-3 py-2 text-sm outline-none focus:ring-2 focus:ring-blue-300" />
                  </div>

                  <!-- Role -->
                  <div>
                    <label class="block text-sm font-medium text-slate-700 mb-1">Role</label>
                    <select v-model="form.set_role"
                      class="w-full rounded-xl border border-blue-200 px-3 py-2 text-sm outline-none focus:ring-2 focus:ring-blue-300">
                      <option value="user">user</option>
                      <option value="admin">admin</option>
                    </select>
                    <p class="mt-1 text-xs text-slate-500">
                      admin = can manage users, forwarders, and FCR.
                    </p>
                  </div>

                  <!-- Password (create only) -->
                  <div v-if="mode === 'create'">
                    <label class="block text-sm font-medium text-slate-700 mb-1">Password</label>
                    <input v-model="form.password" type="password" minlength="6" required
                      class="w-full rounded-xl border border-blue-200 px-3 py-2 text-sm outline-none focus:ring-2 focus:ring-blue-300" />
                  </div>

                  <div class="mt-6 flex justify-end gap-2">
                    <button type="button"
                      class="rounded-xl border border-blue-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-blue-50 transition"
                      @click="closeModal">
                      Cancel
                    </button>

                    <button type="submit" :disabled="saving"
                      class="rounded-xl bg-primary px-4 py-2 text-sm font-medium text-white hover:bg-primary-dark transition disabled:opacity-60">
                      <span v-if="!saving">{{ mode === "create" ? "Create" : "Save" }}</span>
                      <span v-else>Saving...</span>
                    </button>
                  </div>
                </form>
              </DialogPanel>
            </TransitionChild>
          </div>
        </div>
      </Dialog>
    </TransitionRoot>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from "vue";
import api from "../helper/api";
import {
  Dialog,
  DialogPanel,
  DialogTitle,
  TransitionChild,
  TransitionRoot,
} from "@headlessui/vue";
import { useToast } from "vue-toastification";


export default {
  components: { Dialog, DialogPanel, DialogTitle, TransitionChild, TransitionRoot },
  setup() {
    const toast = useToast();
    const loading = ref(false);
    const error = ref("");

    const users = ref([]);
    const count = ref(null);
    const next = ref(null);
    const prev = ref(null);
    const page = ref(1);

    // ✅ search
    const q = ref("");

    // modal state
    const modalOpen = ref(false);
    const mode = ref("create"); // create | edit
    const saving = ref(false);
    const formError = ref("");
    const editingId = ref(null);

    const form = reactive({
      username: "",
      email: "",
      password: "",
      set_role: "user",
    });

    const initialsOf = (username) => (username ? username.slice(0, 2).toUpperCase() : "?");

    const formatDate = (d) => {
      if (!d) return "-";
      return new Date(d).toLocaleString();
    };

    const parsePageFromUrl = (url) => {
      if (!url) return null;
      try {
        const u = new URL(url);
        return u.searchParams.get("page");
      } catch {
        try {
          const u = new URL(url, api.baseURL);
          return u.searchParams.get("page");
        } catch {
          return null;
        }
      }
    };

    const loadUsers = async (customUrl = null) => {
      loading.value = true;
      error.value = "";

      try {
        const params = new URLSearchParams();
        params.append("page", String(page.value));
        if (q.value) params.append("search", q.value);

        const url = customUrl || `users/?${params.toString()}`;

        const res = await api.get(url);
        const data = res.data;

        users.value = data.results || data;
        count.value = data.count ?? null;
        next.value = data.next || null;
        prev.value = data.previous || null;

        const p = parsePageFromUrl(customUrl || url);
        if (p) page.value = Number(p);
      } catch (e) {
        error.value = e.response?.data?.detail || "Failed to load users (admin only).";
      } finally {
        loading.value = false;
      }
    };

    // ✅ Search handlers
    const search = () => {
      page.value = 1;
      loadUsers();
    };

    const clearSearch = () => {
      q.value = "";
      page.value = 1;
      loadUsers();
    };

    const refresh = () => {
      // keep current q/page
      loadUsers();
    };

    const go = (url) => {
      if (!url) return;
      // DRF often returns absolute URL. Convert to relative for axios baseURL.
      const relative = url.replace(api.baseURL, "");
      loadUsers(relative);
    };

    const openCreate = () => {
      mode.value = "create";
      editingId.value = null;

      form.username = "";
      form.email = "";
      form.password = "";
      form.set_role = "user";

      formError.value = "";
      modalOpen.value = true;
    };

    const openEdit = (u) => {
      mode.value = "edit";
      editingId.value = u.id;

      form.username = u.username || "";
      form.email = u.email || "";
      form.password = "";
      form.set_role = u.role === "admin" ? "admin" : "user";

      formError.value = "";
      modalOpen.value = true;
    };

    const closeModal = () => {
      modalOpen.value = false;
    };

    const saveUser = async () => {
      formError.value = "";
      saving.value = true;

      try {
        if (mode.value === "create") {
          await api.post("users/", {
            username: form.username,
            email: form.email,
            password: form.password,
            set_role: form.set_role,
          });
          toast.success("User created successfully.");
        } else {
          await api.put(`users/${editingId.value}/`, {
            username: form.username,
            email: form.email,
            set_role: form.set_role,
          });
          toast.info("User updated successfully.");
        }

        closeModal();
        loadUsers();
      } catch (e) {
        const data = e.response?.data;
        if (data?.username) formError.value = data.username[0];
        else if (data?.email) formError.value = data.email[0];
        else if (data?.password) formError.value = data.password[0];
        else formError.value = data?.detail || data?.error || "Save failed.";
      } finally {
        saving.value = false;
      }
    };

    const confirmDelete = async (u) => {
      const ok = confirm(`Delete user "${u.username}"?`);
      if (!ok) return;

      try {
        await api.delete(`users/${u.id}/`);
        loadUsers();
        toast.error("User deleted successfully.");
      } catch (e) {
        alert(e.response?.data?.detail || "Delete failed.");
      }
    };

    onMounted(() => loadUsers());

    return {
      loading,
      error,
      users,
      count,
      next,
      prev,
      page,

      q,
      search,
      clearSearch,
      refresh,
      go,

      initialsOf,
      formatDate,

      modalOpen,
      mode,
      form,
      saving,
      formError,
      openCreate,
      openEdit,
      closeModal,
      saveUser,
      confirmDelete,
    };
  },
};
</script>

<style scoped></style>
