<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex flex-col gap-4 md:flex-row md:items-start md:justify-between">
      <div>
        <h2 class="text-lg font-semibold text-slate-900">Forwarders</h2>
        <p class="text-sm text-slate-500">Manage forwarding companies.</p>
      </div>

      <div class="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-end">
        <!-- Search -->
        <div class="flex items-center gap-2">
          <input v-model.trim="q" @keyup.enter="search" type="text" placeholder="Search forwarder name..."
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
          <button
            class="rounded-xl border border-blue-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-blue-50 transition"
            @click="loadForwarders">
            Refresh
          </button>

          <button
            class="rounded-xl bg-primary px-4 py-2 text-sm font-medium text-white hover:bg-primary-dark transition"
            @click="openCreate">
            + New Forwarder
          </button>
        </div>
      </div>
    </div>

    <!-- Error -->
    <div v-if="error" class="rounded-xl bg-red-50 border border-red-200 px-3 py-2 text-sm text-red-700">
      {{ error }}
    </div>

    <!-- Table -->
    <div class="rounded-2xl border border-blue-200 bg-white p-6 shadow-sm">
      <h3 class="text-sm font-semibold text-slate-900">Forwarder List</h3>

      <div v-if="loading" class="mt-4 text-sm text-slate-600">Loading...</div>

      <div v-else class="mt-4 overflow-x-auto">
        <table class="w-full text-sm">
          <thead>
            <tr class="text-left text-slate-500">
              <th @click="sortBy('id')" class="py-2 cursor-pointer">
                NO
                <span v-if="sortField === 'id'">
                  {{ sortDir === "asc" ? "▲" : "▼" }}
                </span>
              </th>

              <th @click="sortBy('name')" class="py-2 cursor-pointer">
                Name
                <span v-if="sortField === 'name'">
                  {{ sortDir === "asc" ? "▲" : "▼" }}
                </span>
              </th>

              <th @click="sortBy('created_at')" class="py-2 cursor-pointer">
                Created
                <span v-if="sortField === 'created_at'">
                  {{ sortDir === "asc" ? "▲" : "▼" }}
                </span>
              </th>

              <th @click="sortBy('updated_at')" class="py-2 cursor-pointer">
                Updated
                <span v-if="sortField === 'updated_at'">
                  {{ sortDir === "asc" ? "▲" : "▼" }}
                </span>
              </th>

              <th class="py-2">Created At</th>

              <th class="py-2 text-right">Actions</th>
            </tr>
          </thead>

          <tbody>
            <tr v-for="f in rows" :key="f.id" class="border-t border-blue-100">
              <td class="py-2 font-medium">{{ f.id }}</td>

              <td class="py-2 font-medium text-slate-900">
                {{ f.name }}
              </td>

              <td class="py-2 text-slate-700">
                {{ f.created_by_username || "-" }}
              </td>

              <td class="py-2 text-slate-700">
                {{ f.updated_by_username || "-" }}
              </td>

              <td class="py-2 text-slate-600">
                {{ formatDate(f.created_at) }}
              </td>

              <td class="py-2 text-right">
                <div class="inline-flex items-center gap-2">

                  <!-- Edit -->
                  <button
                    class="inline-flex items-center justify-center rounded-xl border border-blue-200 bg-white p-2 text-blue-700 hover:bg-blue-50 transition"
                    @click="openEdit(f)" title="Edit">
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
                    @click="confirmDelete(f)" title="Delete">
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

            <tr v-if="rows.length === 0">
              <td colspan="6" class="py-6 text-center text-slate-500">
                No forwarders found.
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Modal -->
    <TransitionRoot as="template" :show="modalOpen">
      <Dialog as="div" class="relative z-50" @close="closeModal">
        <div class="fixed inset-0 bg-slate-900/40" />

        <div class="fixed inset-0 flex items-center justify-center p-4">
          <DialogPanel class="w-full max-w-md rounded-2xl bg-white p-6 shadow-xl border border-blue-200">
            <DialogTitle class="text-base font-semibold text-slate-900">
              {{ mode === "create" ? "New Forwarder" : "Edit Forwarder" }}
            </DialogTitle>

            <p class="mt-1 text-sm text-slate-500">
              Enter forwarder information.
            </p>

            <div v-if="formError"
              class="mt-4 rounded-xl bg-red-50 border border-red-200 px-3 py-2 text-sm text-red-700">
              {{ formError }}
            </div>

            <form class="mt-4 space-y-4" @submit.prevent="save">
              <!-- Name -->
              <div>
                <label class="block text-sm font-medium text-slate-700 mb-1">
                  Forwarder Name
                </label>

                <input v-model.trim="form.name" type="text" required
                  class="w-full rounded-xl border border-blue-200 px-3 py-2 text-sm outline-none focus:ring-2 focus:ring-blue-300" />
              </div>

              <!-- Buttons -->
              <div class="mt-6 flex justify-end gap-2">
                <button type="button"
                  class="rounded-xl border border-blue-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-blue-50 transition"
                  @click="closeModal">
                  Cancel
                </button>

                <button type="submit" :disabled="saving"
                  class="rounded-xl bg-primary px-4 py-2 text-sm font-medium text-white hover:bg-primary-dark transition disabled:opacity-60">
                  <span v-if="!saving">
                    {{ mode === "create" ? "Create" : "Save" }}
                  </span>
                  <span v-else>Saving...</span>
                </button>
              </div>
            </form>
          </DialogPanel>
        </div>
      </Dialog>
    </TransitionRoot>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from "vue";
import api from "../helper/api";
import { Dialog, DialogPanel, DialogTitle, TransitionRoot } from "@headlessui/vue";
import { useToast } from "vue-toastification";
export default {
  components: {
    Dialog,
    DialogPanel,
    DialogTitle,
    TransitionRoot,
  },

  setup() {
    const toast = useToast();
    const sortField = ref("id");
    const sortDir = ref("desc"); // asc | desc

    const q = ref(""); // ✅ search text

    const rows = ref([]);
    const loading = ref(false);
    const error = ref("");

    // modal
    const modalOpen = ref(false);
    const mode = ref("create"); // create | edit
    const saving = ref(false);
    const formError = ref("");
    const editId = ref(null);

    const form = reactive({
      name: "",
    });

    // Format date
    const formatDate = (d) => {
      if (!d) return "-";
      return new Date(d).toLocaleString();
    };

    // Load list (with ordering + search)
    const loadForwarders = async () => {
      loading.value = true;
      error.value = "";

      try {
        const ordering = (sortDir.value === "desc" ? "-" : "") + sortField.value;

        const params = new URLSearchParams();
        params.append("ordering", ordering);

        // ✅ DRF SearchFilter uses `search=...`
        if (q.value) params.append("search", q.value);

        const res = await api.get(`forwarders/?${params.toString()}`);
        rows.value = res.data.results || res.data;
      } catch (e) {
        error.value = e.response?.data?.detail || "Failed to load forwarders.";
      } finally {
        loading.value = false;
      }
    };

    // Sorting
    const sortBy = (field) => {
      if (sortField.value === field) {
        sortDir.value = sortDir.value === "asc" ? "desc" : "asc";
      } else {
        sortField.value = field;
        sortDir.value = "asc";
      }
      loadForwarders();
    };

    // Search actions
    const search = () => loadForwarders();
    const clearSearch = () => {
      q.value = "";
      loadForwarders();
    };

    // Open create
    const openCreate = () => {
      mode.value = "create";
      editId.value = null;

      form.name = "";
      formError.value = "";
      modalOpen.value = true;
    };

    // Open edit
    const openEdit = (f) => {
      mode.value = "edit";
      editId.value = f.id;

      form.name = f.name || "";
      formError.value = "";
      modalOpen.value = true;
    };

    // Close modal
    const closeModal = () => {
      modalOpen.value = false;
    };

    // Save
    const save = async () => {
      formError.value = "";
      saving.value = true;

      try {
        if (mode.value === "create") {
          await api.post("forwarders/", { name: form.name });
          toast.success("Forwarder created successfully.");
        } else {
          await api.put(`forwarders/${editId.value}/`, { name: form.name });
          toast.info("Forwarder updated successfully.");
        }

        closeModal();
        loadForwarders();
      } catch (e) {
        formError.value =
          e.response?.data?.name?.[0] ||
          e.response?.data?.detail ||
          "Save failed.";
      } finally {
        saving.value = false;
      }
    };

    // Delete
    const confirmDelete = async (f) => {
      const ok = confirm(`Delete "${f.name}" ?`);
      if (!ok) return;

      try {
        await api.delete(`forwarders/${f.id}/`);
        toast.error("Forwarder deleted successfully.");
        loadForwarders();
      } catch (e) {
        alert("Delete failed.");
      }
    };

    onMounted(() => {
      loadForwarders();
    });

    return {
      rows,
      loading,
      error,

      q,
      search,
      clearSearch,

      modalOpen,
      mode,
      form,
      saving,
      formError,

      loadForwarders,
      openCreate,
      openEdit,
      closeModal,
      save,
      confirmDelete,

      formatDate,

      sortBy,
      sortField,
      sortDir,
    };
  },
};
</script>

<style scoped></style>
