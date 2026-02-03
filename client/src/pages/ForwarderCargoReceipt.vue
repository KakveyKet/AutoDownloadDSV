<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex flex-col gap-4 md:flex-row md:items-start md:justify-between">
      <div>
        <h2 class="text-lg font-semibold text-slate-900">Forwarder Cargo Receipt (FCR)</h2>
        <p class="text-sm text-slate-500">Upload and manage PDF cargo receipts.</p>
      </div>

      <button
        type="button"
        class="rounded-xl border border-blue-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-blue-50 transition"
        @click="refresh"
      >
        Refresh
      </button>
    </div>

    <!-- ✅ Tool Card (Upload + Filters + Search) -->
    <div class="rounded-2xl border border-blue-200 bg-white p-6 shadow-sm space-y-6">
      <!-- Top row: title + quick actions -->
      <div class="flex flex-col gap-3 md:flex-row md:items-start md:justify-between">
        <div>
          <h3 class="text-sm font-semibold text-slate-900">Tools</h3>
          <p class="mt-1 text-xs text-slate-500">
            Upload FCR PDFs and filter/search your uploaded files.
          </p>
        </div>

        <div class="flex flex-wrap gap-2">
          <button
            type="button"
            class="rounded-xl border border-blue-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-blue-50 transition disabled:opacity-60"
            :disabled="uploading"
            @click="clearForm"
            title="Reset upload"
          >
            Reset Upload
          </button>

          <button
            type="button"
            class="rounded-xl border border-blue-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-blue-50 transition"
            @click="clearAllFilters"
            title="Clear filters"
          >
            Clear Filters
          </button>
        </div>
      </div>

      <!-- ✅ Content grid: Upload (left) + Filters (right) -->
      <div class="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <!-- Upload -->
        <div class="rounded-2xl border border-blue-200 bg-blue-50/20 p-4">
          <div class="flex items-start justify-between gap-4">
            <div>
              <h4 class="text-sm font-semibold text-slate-900">Upload FCR PDF</h4>
              <p class="mt-1 text-xs text-slate-500">Drag & drop your PDF or click to browse.</p>
            </div>
          </div>

          <!-- Messages -->
          <div
            v-if="uploadError"
            class="mt-4 rounded-xl bg-red-50 border border-red-200 px-3 py-2 text-sm text-red-700"
          >
            {{ uploadError }}
          </div>

          <div
            v-if="uploadSuccess"
            class="mt-4 rounded-xl bg-green-50 border border-green-200 px-3 py-2 text-sm text-green-700"
          >
            {{ uploadSuccess }}
          </div>

          <form class="mt-4 space-y-4" @submit.prevent="submitUpload">
            <!-- Dropzone -->
            <label
              class="group relative flex cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed p-6 transition"
              :class="[
                uploading
                  ? 'border-blue-200 bg-blue-50/50 cursor-not-allowed'
                  : (file
                      ? 'border-blue-300 bg-blue-50/40 hover:bg-blue-50'
                      : 'border-slate-200 bg-white hover:border-blue-300 hover:bg-blue-50/40')
              ]"
              @dragover.prevent
              @drop.prevent="onDropFile"
            >
              <input
                ref="fileInput"
                type="file"
                accept="application/pdf"
                class="sr-only"
                :disabled="uploading"
                @change="onFileChange"
                required
              />

              <div
                class="flex h-12 w-12 items-center justify-center rounded-2xl border"
                :class="file ? 'border-blue-200 bg-blue-50 text-blue-700' : 'border-slate-200 bg-white text-slate-500'"
              >
                <!-- Lucide: file-up -->
                <svg xmlns="http://www.w3.org/2000/svg" class="h-6 w-6" viewBox="0 0 24 24"
                  fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
                  <path d="M14 2v6h6" />
                  <path d="M12 12v6" />
                  <path d="M9.5 14.5 12 12l2.5 2.5" />
                </svg>
              </div>

              <div class="mt-3 text-center">
                <p class="text-sm font-medium text-slate-900">
                  <span v-if="!file">Drop PDF here</span>
                  <span v-else>Ready to upload</span>
                </p>
                <p class="mt-1 text-xs text-slate-500">
                  <span v-if="!file">or click to browse</span>
                  <span v-else class="truncate max-w-[28rem] inline-block">{{ file.name }}</span>
                </p>
              </div>

              <div class="mt-4 flex flex-wrap items-center justify-center gap-2">
                <span class="inline-flex items-center rounded-full border border-slate-200 bg-white px-2.5 py-1 text-xs font-medium text-slate-700">
                  PDF only
                </span>
                <span class="inline-flex items-center rounded-full border border-slate-200 bg-white px-2.5 py-1 text-xs font-medium text-slate-700">
                  Auto extract INV.NO
                </span>
              </div>
            </label>

            <!-- Selected file row -->
            <div class="rounded-2xl border border-blue-200 bg-white p-4">
              <div class="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                <div class="min-w-0">
                  <p class="text-xs text-slate-500">Selected file</p>
                  <p class="mt-1 truncate text-sm font-medium text-slate-900">
                    {{ file ? file.name : "No file selected" }}
                  </p>
                </div>

                <div class="flex items-center gap-2">
                  <button
                    type="button"
                    class="rounded-xl border border-blue-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-blue-50 transition disabled:opacity-60"
                    :disabled="uploading"
                    @click="clearForm"
                  >
                    Clear
                  </button>

                  <button
                    type="submit"
                    :disabled="uploading || !file"
                    class="rounded-xl bg-primary px-5 py-2.5 text-sm font-medium text-white hover:bg-primary-dark transition disabled:opacity-60"
                  >
                    <span v-if="!uploading">Upload</span>
                    <span v-else>Uploading...</span>
                  </button>
                </div>
              </div>

              <!-- Progress -->
              <div v-if="uploading" class="mt-4">
                <div class="flex justify-between text-xs text-slate-600 mb-1">
                  <span>Uploading...</span>
                  <span>{{ uploadProgress }}%</span>
                </div>

                <div class="h-2 w-full bg-blue-100 rounded-full overflow-hidden">
                  <div class="h-full bg-primary transition-all" :style="{ width: uploadProgress + '%' }"></div>
                </div>
              </div>
            </div>
          </form>
        </div>

        <!-- Filters -->
        <div class="rounded-2xl border border-blue-200 bg-blue-50/20 p-4">
          <div class="flex items-start justify-between gap-3">
            <div>
              <h4 class="text-sm font-semibold text-slate-900">Filter & Search</h4>
              <p class="mt-1 text-xs text-slate-500">Search by invoice/file/user + filter by date.</p>
            </div>
          </div>

          <div class="mt-4 space-y-4">
            <!-- ✅ Search -->
            <div>
              <label class="block text-xs font-medium text-slate-700 mb-1">Search</label>
              <div class="flex gap-2">
                <div class="relative w-full">
                  <span class="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-slate-400">
                    <!-- Lucide: search -->
                    <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" viewBox="0 0 24 24"
                      fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                      <circle cx="11" cy="11" r="8" />
                      <path d="m21 21-4.3-4.3" />
                    </svg>
                  </span>

                  <input
                    v-model.trim="q"
                    @keyup.enter="applyFilters"
                    type="text"
                    placeholder="INV.NO / file name / uploaded by..."
                    class="w-full rounded-xl border border-blue-200 bg-white pl-10 pr-3 py-2 text-sm outline-none focus:ring-2 focus:ring-blue-300"
                  />
                </div>

                <button
                  type="button"
                  class="rounded-xl border border-blue-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-blue-50 transition"
                  @click="applyFilters"
                >
                  Search
                </button>
              </div>

              <!-- <p class="mt-2 text-xs text-slate-500">
                This calls backend param <code class="px-1 rounded bg-white border">search=</code>.
                (file name + uploaded_by username/email)
              </p> -->
            </div>

            <!-- ✅ Date range -->
            <div class="grid grid-cols-1 gap-3 sm:grid-cols-2">
              <div>
                <label class="block text-xs font-medium text-slate-700 mb-1">From</label>
                <input
                  v-model="dateFrom"
                  type="date"
                  class="w-full rounded-xl border border-blue-200 bg-white px-3 py-2 text-sm outline-none focus:ring-2 focus:ring-blue-300"
                />
              </div>

              <div>
                <label class="block text-xs font-medium text-slate-700 mb-1">To</label>
                <input
                  v-model="dateTo"
                  type="date"
                  class="w-full rounded-xl border border-blue-200 bg-white px-3 py-2 text-sm outline-none focus:ring-2 focus:ring-blue-300"
                />
              </div>
            </div>

            <!-- ✅ Rows per page -->
            <div class="flex items-center justify-between gap-3">
              <div class="flex items-center gap-2">
                <span class="text-xs text-slate-500">Rows</span>
                <select
                  v-model.number="pageSize"
                  class="rounded-xl border border-blue-200 bg-white px-3 py-2 text-sm text-slate-700 outline-none focus:ring-2 focus:ring-blue-300"
                  @change="changePageSize"
                >
                  <option :value="50">50</option>
                  <option :value="100">100</option>
                  <option :value="200">200</option>
                </select>
              </div>

              <div class="text-xs text-slate-500">
                Page {{ page }} <span v-if="count !== null">• Total {{ count }}</span>
              </div>
            </div>

            <!-- ✅ Action buttons -->
            <div class="flex flex-col sm:flex-row gap-2">
              <button
                type="button"
                class="w-full rounded-xl bg-primary px-4 py-2 text-sm font-medium text-white hover:bg-primary-dark transition"
                @click="applyFilters"
              >
                Apply Filters
              </button>

              <button
                type="button"
                class="w-full rounded-xl border border-blue-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-blue-50 transition"
                @click="clearAllFilters"
              >
                Clear
              </button>
            </div>

            <!-- <p class="text-xs text-slate-500">
              Backend params:
              <code class="px-1 rounded bg-white border">page</code>,
              <code class="px-1 rounded bg-white border">page_size</code>,
              <code class="px-1 rounded bg-white border">from</code>,
              <code class="px-1 rounded bg-white border">to</code>,
              <code class="px-1 rounded bg-white border">search</code>
            </p> -->
          </div>
        </div>
      </div>
    </div>

    <!-- List -->
    <div class="rounded-2xl border border-blue-200 bg-white p-6 shadow-sm">
      <div class="flex items-center justify-between">
        <h3 class="text-sm font-semibold text-slate-900">Uploaded Files</h3>

        <div class="flex items-center gap-2">
          <button
            class="rounded-xl border border-blue-200 bg-white px-3 py-2 text-xs font-medium text-slate-700 hover:bg-blue-50 transition disabled:opacity-50"
            :disabled="!prev"
            @click="go(prev)"
          >
            Prev
          </button>

          <button
            class="rounded-xl border border-blue-200 bg-white px-3 py-2 text-xs font-medium text-slate-700 hover:bg-blue-50 transition disabled:opacity-50"
            :disabled="!next"
            @click="go(next)"
          >
            Next
          </button>
        </div>
      </div>

      <div v-if="loadingList" class="mt-4 text-sm text-slate-600">Loading...</div>

      <div v-else class="mt-4 overflow-x-auto">
        <table class="w-full text-sm table-fixed">
          <thead>
            <tr class="text-left text-slate-500">
              <th class="py-2 w-16">No</th>
              <th class="py-2 w-[28rem]">File Name</th>
              <th class="py-2">INV.NO</th>
              <th class="py-2 w-44">Uploaded By</th>
              <th class="py-2 w-56">Date</th>
              <th class="py-2 w-32 text-right">Actions</th>
            </tr>
          </thead>

          <tbody>
            <tr v-for="row in rows" :key="row.id" class="border-t border-blue-100 align-top">
              <td class="py-2 font-medium">{{ row.id }}</td>

              <td class="py-2">
                <div class="flex flex-col gap-1">
                  <div class="break-words whitespace-normal text-slate-800">
                    {{ row.file_name || (row.file ? row.file.split('/').pop() : '-') }}
                  </div>

                  <a
                    v-if="row.file"
                    :href="fullFileUrl(row.file)"
                    target="_blank"
                    class="inline-flex items-center gap-1 text-primary hover:underline text-xs"
                    title="Open PDF"
                  >
                    <!-- Lucide: external-link -->
                    <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" viewBox="0 0 24 24"
                      fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                      <path d="M15 3h6v6" />
                      <path d="M10 14 21 3" />
                      <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6" />
                    </svg>
                    Open
                  </a>
                </div>
              </td>

              <td class="py-2">
                <div class="flex flex-wrap gap-2">
                  <span
                    v-for="inv in (row.inv_numbers || [])"
                    :key="inv"
                    class="inline-flex items-center rounded-full border border-blue-200 bg-blue-50 px-2.5 py-1 text-xs font-medium text-blue-700"
                  >
                    {{ inv }}
                  </span>
                  <span v-if="!row.inv_numbers || row.inv_numbers.length === 0" class="text-slate-400">-</span>
                </div>
              </td>

              <td class="py-2 text-slate-700 break-words whitespace-normal">
                {{ row.uploaded_by_username || "-" }}
              </td>

              <td class="py-2 text-slate-600 break-words whitespace-normal">
                {{ formatDate(row.created_at) }}
              </td>

              <td class="py-2 text-right">
                <div class="inline-flex items-center gap-2">
                  <!-- Download ZIP -->
                  <button
                    class="inline-flex items-center justify-center rounded-xl border border-blue-200 bg-white p-2 text-slate-700 hover:bg-blue-50 transition"
                    @click="downloadInvZip(row)"
                    title="Download ZIP"
                  >
                    <!-- Lucide: download -->
                    <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" viewBox="0 0 24 24"
                      fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                      <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                      <path d="M7 10l5 5 5-5" />
                      <path d="M12 15V3" />
                    </svg>
                  </button>

                  <!-- Delete -->
                  <button
                    @click="confirmDelete(row)"
                    :disabled="deletingId === row.id"
                    class="inline-flex items-center justify-center rounded-xl border border-red-200 bg-red-50 p-2 text-red-700 hover:bg-red-100 transition disabled:opacity-50"
                    :title="deletingId === row.id ? 'Deleting...' : 'Delete'"
                  >
                    <!-- Lucide: trash -->
                    <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" viewBox="0 0 24 24"
                      fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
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
              <td colspan="6" class="py-6 text-center text-slate-500">No files uploaded.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Modal kept (unchanged) -->
    <TransitionRoot as="template" :show="invModal.open">
      <Dialog as="div" class="relative z-50" @close="closeInvModal">
        <div class="fixed inset-0 bg-slate-900/40" />
        <div class="fixed inset-0 flex items-center justify-center p-4">
          <DialogPanel class="w-full max-w-lg rounded-2xl bg-white p-6 shadow-xl border border-blue-200">
            <DialogTitle class="text-base font-semibold text-slate-900">Select INV.NO to download</DialogTitle>
            <p class="mt-1 text-sm text-slate-500">
              Choose which invoice numbers you want. Each download is the same PDF but renamed.
            </p>

            <div
              v-if="invModal.error"
              class="mt-4 rounded-xl bg-red-50 border border-red-200 px-3 py-2 text-sm text-red-700"
            >
              {{ invModal.error }}
            </div>

            <div class="mt-4 rounded-2xl border border-blue-200 bg-white overflow-hidden">
              <div class="flex items-center justify-between px-4 py-3 bg-blue-50 border-b border-blue-200">
                <label class="flex items-center gap-2 text-sm font-medium text-slate-800">
                  <input type="checkbox" class="h-4 w-4 rounded border-blue-300"
                    :checked="allSelected" @change="toggleSelectAll($event.target.checked)" />
                  Select all
                </label>
                <span class="text-xs text-slate-500">{{ invModal.selected.size }} selected</span>
              </div>

              <div class="max-h-72 overflow-auto px-4 py-3 space-y-2">
                <label
                  v-for="inv in invModal.invNos"
                  :key="inv"
                  class="flex items-center justify-between gap-3 rounded-xl border border-blue-100 px-3 py-2 hover:bg-blue-50/60 transition"
                >
                  <div class="flex items-center gap-3">
                    <input type="checkbox" class="h-4 w-4 rounded border-blue-300"
                      :checked="invModal.selected.has(inv)" @change="toggleInv(inv)" />
                    <span class="text-sm font-medium text-slate-900">{{ inv }}</span>
                  </div>
                  <span class="text-xs text-slate-500">→ {{ inv }}_FCR.pdf</span>
                </label>

                <div v-if="!invModal.invNos.length" class="py-6 text-center text-sm text-slate-500">
                  No INV.NO found.
                </div>
              </div>
            </div>

            <div class="mt-5 flex flex-wrap justify-end gap-2">
              <button type="button"
                class="rounded-xl border border-blue-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-blue-50 transition"
                @click="closeInvModal">
                Cancel
              </button>

              <button type="button"
                class="rounded-xl bg-primary px-4 py-2 text-sm font-medium text-white hover:bg-primary-dark transition disabled:opacity-60"
                :disabled="invModal.selected.size === 0 || invModal.downloading"
                @click="downloadSelectedInv">
                <span v-if="!invModal.downloading">Download Selected ({{ invModal.selected.size }})</span>
                <span v-else>Downloading...</span>
              </button>
            </div>
          </DialogPanel>
        </div>
      </Dialog>
    </TransitionRoot>
  </div>
</template>

<script>
import { ref, onMounted, computed } from "vue";
import api from "../helper/api";
import { Dialog, DialogPanel, DialogTitle, TransitionRoot } from "@headlessui/vue";
import JSZip from "jszip";
import { saveAs } from "file-saver";
import { useToast } from "vue-toastification";

export default {
  setup() {
    const deletingId = ref(null);
    const toast = useToast();
    // Upload
    const file = ref(null);
    const fileInput = ref(null);
    const uploading = ref(false);
    const uploadProgress = ref(0);
    const uploadError = ref("");
    const uploadSuccess = ref("");

    // List
    const rows = ref([]);
    const loadingList = ref(false);

    // ✅ Pagination
    const page = ref(1);
    const pageSize = ref(50);
    const count = ref(null);
    const next = ref(null);
    const prev = ref(null);

    // ✅ Filters
    const q = ref("");          // search
    const dateFrom = ref("");   // from
    const dateTo = ref("");     // to

    const BACKEND = api.defaults.baseURL.replace(/\/api\/?$/, "");

    // Modal
    const invModal = ref({
      open: false,
      row: null,
      invNos: [],
      selected: new Set(),
      downloading: false,
      error: "",
      pdfBlob: null,
    });

    const allSelected = computed(() => {
      return invModal.value.invNos.length > 0 &&
        invModal.value.selected.size === invModal.value.invNos.length;
    });

    const closeInvModal = () => {
      invModal.value.open = false;
      invModal.value.row = null;
      invModal.value.invNos = [];
      invModal.value.selected = new Set();
      invModal.value.downloading = false;
      invModal.value.error = "";
      invModal.value.pdfBlob = null;
    };

    const toggleInv = (inv) => {
      const s = invModal.value.selected;
      if (s.has(inv)) s.delete(inv);
      else s.add(inv);
      invModal.value.selected = new Set(s);
    };

    const toggleSelectAll = (checked) => {
      if (!checked) {
        invModal.value.selected = new Set();
        return;
      }
      invModal.value.selected = new Set(invModal.value.invNos);
    };

    const fullFileUrl = (path) => {
      if (!path) return "#";
      if (path.startsWith("http")) return path;
      return `${BACKEND}${path.startsWith("/") ? "" : "/"}${path}`;
    };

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
          const u = new URL(url, api.defaults.baseURL);
          return u.searchParams.get("page");
        } catch {
          return null;
        }
      }
    };

    const toRelative = (url) => {
      if (!url) return null;
      const base = api.defaults.baseURL;
      return url.startsWith(base) ? url.replace(base, "") : url;
    };

    const downloadBlobAs = (blob, filename) => {
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
    };

    // ✅ Build list URL: pagination + filters
    const buildListUrl = () => {
      const params = new URLSearchParams();
      params.set("page", String(page.value));
      params.set("page_size", String(pageSize.value));

      if (q.value) params.set("search", q.value);
      if (dateFrom.value) params.set("from", dateFrom.value);
      if (dateTo.value) params.set("to", dateTo.value);

      return `fcr/?${params.toString()}`;
    };

    const loadList = async (customUrl = null) => {
      loadingList.value = true;
      try {
        const url = customUrl || buildListUrl();
        const res = await api.get(url);

        const data = res.data;
        rows.value = data.results || data || [];
        count.value = data.count ?? null;
        next.value = data.next || null;
        prev.value = data.previous || null;

        const p = parsePageFromUrl(customUrl || url);
        if (p) page.value = Number(p);
      } finally {
        loadingList.value = false;
      }
    };

    const refresh = () => loadList();

    const go = (url) => {
      if (!url) return;
      loadList(toRelative(url));
    };

    const changePageSize = () => {
      page.value = 1;
      loadList();
    };

    // ✅ Apply filters
    const applyFilters = () => {
      page.value = 1;
      loadList();
    };

    const clearAllFilters = () => {
      q.value = "";
      dateFrom.value = "";
      dateTo.value = "";
      page.value = 1;
      loadList();
    };

    // Upload
    const onFileChange = (e) => {
      uploadError.value = "";
      uploadSuccess.value = "";
      const f = e.target.files[0];
      if (!f) return;

      if (f.type !== "application/pdf") {
        uploadError.value = "Only PDF files allowed.";
        clearForm();
        return;
      }
      file.value = f;
    };

    const onDropFile = (e) => {
      uploadError.value = "";
      uploadSuccess.value = "";
      const f = e.dataTransfer?.files?.[0];
      if (!f) return;

      if (f.type !== "application/pdf") {
        uploadError.value = "Only PDF files allowed.";
        clearForm();
        return;
      }

      file.value = f;

      if (fileInput.value) {
        const dt = new DataTransfer();
        dt.items.add(f);
        fileInput.value.files = dt.files;
      }
    };

    const clearForm = () => {
      file.value = null;
      uploadProgress.value = 0;
      uploadError.value = "";
      uploadSuccess.value = "";
      if (fileInput.value) fileInput.value.value = "";
    };

    const submitUpload = async () => {
      uploadError.value = "";
      uploadSuccess.value = "";

      if (!file.value) {
        uploadError.value = "Please select a PDF file.";
        return;
      }

      uploading.value = true;

      try {
        const fd = new FormData();
        fd.append("file", file.value);

        await api.post("fcr/", fd, {
          headers: { "Content-Type": "multipart/form-data" },
          onUploadProgress(e) {
            if (e.total) uploadProgress.value = Math.round((e.loaded * 100) / e.total);
          },
        });
        

        uploadSuccess.value = "Upload successful!";
        toast.success("Upload successful!");
        clearForm();

        page.value = 1;
        loadList();
        toast
      } catch (err) {
        uploadError.value = err.response?.data?.detail || err.response?.data?.error || "Upload failed.";
      } finally {
        uploading.value = false;
      }
    };

    // Actions
    const downloadInvZip = async (row) => {
      if (!row.file) {
        alert("No file found for this row.");
        return;
      }

      try {
        const invRes = await api.get(`fcr/${row.id}/extract-inv/`);
        const invNos = invRes.data.inv_numbers || invRes.data.inv_nos || [];

        if (!invNos.length) {
          alert("No INV.NO found in this PDF.");
          return;
        }

        const pdfUrl = fullFileUrl(row.file);
        const fileRes = await fetch(pdfUrl);
        if (!fileRes.ok) throw new Error("Failed to fetch PDF file");
        const blob = await fileRes.blob();

        const zip = new JSZip();
        const originalName =
          row.file_name || (row.file ? row.file.split("/").pop() : "FCR.pdf") || "FCR.pdf";
        const base = originalName.replace(/\.pdf$/i, "");

        invNos.forEach((inv) => zip.file(`${inv}_FCR.pdf`, blob));

        const zipBlob = await zip.generateAsync({ type: "blob" });
        saveAs(zipBlob, `${base}.zip`);
      } catch (err) {
        alert(err?.message || "Failed to generate ZIP.");
      }
    };

    const confirmDelete = async (row) => {
      const ok = confirm(`Are you sure you want to delete:\n\n${row.file_name || "this file"} ?`);
      if (!ok) return;

      deletingId.value = row.id;

      try {
        await api.delete(`fcr/${row.id}/`);
        toast.success("File deleted successfully!");
        rows.value = rows.value.filter((r) => r.id !== row.id);

        if (rows.value.length === 0 && prev.value) {
          go(prev.value);
        } else {
          loadList();
        }
      } catch (err) {
        alert(err.response?.data?.detail || err.response?.data?.error || "Delete failed.");
      } finally {
        deletingId.value = null;
      }
    };

    const downloadSelectedInv = async () => {
      invModal.value.error = "";
      invModal.value.downloading = true;

      try {
        const blob = invModal.value.pdfBlob;
        if (!blob) {
          invModal.value.error = "PDF file is not ready. Please try again.";
          return;
        }

        const selected = Array.from(invModal.value.selected);
        selected.forEach((inv) => downloadBlobAs(blob, `${inv}_FCR.pdf`));
        closeInvModal();
      } finally {
        invModal.value.downloading = false;
      }
    };

    onMounted(() => loadList());

    return {
      // upload
      file,
      fileInput,
      uploading,
      uploadProgress,
      uploadError,
      uploadSuccess,
      onFileChange,
      onDropFile,
      clearForm,
      submitUpload,

      // list
      rows,
      loadingList,
      refresh,
      fullFileUrl,
      formatDate,

      // pagination
      page,
      pageSize,
      count,
      next,
      prev,
      go,
      changePageSize,

      // filters
      q,
      dateFrom,
      dateTo,
      applyFilters,
      clearAllFilters,

      // actions
      deletingId,
      confirmDelete,
      downloadInvZip,

      // modal
      invModal,
      allSelected,
      closeInvModal,
      toggleInv,
      toggleSelectAll,
      downloadSelectedInv,
    };
  },
};
</script>

<style scoped></style>
