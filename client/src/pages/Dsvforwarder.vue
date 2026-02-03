<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex flex-col gap-4 md:flex-row md:items-start md:justify-between">
      <div>
        <h2 class="text-lg font-semibold text-slate-900">Invoice from FCR</h2>
        <p class="text-sm text-slate-500">Upload and manage invoice files generated from FCR.</p>
      </div>

      <button
        type="button"
        class="inline-flex items-center gap-2 rounded-xl border border-blue-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-blue-50 transition"
        @click="refresh"
      >
        <RefreshCw class="h-4 w-4" />
        Refresh
      </button>
    </div>

    <!-- ✅ Combined Upload + Filter Card -->
    <div class="rounded-2xl border border-blue-200 bg-white p-6 shadow-sm">
      <div class="flex flex-col gap-4 md:flex-row md:items-start md:justify-between">
        <div>
          <h3 class="text-sm font-semibold text-slate-900">Invoice FCR</h3>
          <p class="mt-1 text-xs text-slate-500">Upload invoice files and filter the list.</p>
        </div>

        <div class="flex items-center gap-2">
          <button
            type="button"
            class="rounded-xl border border-blue-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-blue-50 transition"
            @click="refresh"
          >
            Refresh
          </button>

          <button
            type="button"
            class="rounded-xl border border-blue-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-blue-50 transition disabled:opacity-60"
            :disabled="uploading"
            @click="clearForm"
          >
            Reset Upload
          </button>
        </div>
      </div>

      <!-- ✅ Upload error/success -->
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

      <!-- ✅ Two Column Layout -->
      <div class="mt-5 grid grid-cols-1 gap-6 lg:grid-cols-12">
        <!-- LEFT: Upload -->
        <div class="lg:col-span-5">
          <form class="space-y-4" @submit.prevent="submitUpload">
            <!-- Dropzone -->
            <label
              class="group relative flex cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed p-6 transition"
              :class="[
                uploading
                  ? 'border-blue-200 bg-blue-50/50 cursor-not-allowed'
                  : (file
                      ? 'border-blue-300 bg-blue-50/40 hover:bg-blue-50'
                      : 'border-slate-200 bg-slate-50 hover:border-blue-300 hover:bg-blue-50/40')
              ]"
              @dragover.prevent
              @drop.prevent="onDropFile"
            >
              <input
                ref="fileInput"
                type="file"
                class="sr-only"
                :disabled="uploading"
                @change="onFileChange"
                required
              />

              <div
                class="flex h-12 w-12 items-center justify-center rounded-2xl border"
                :class="file ? 'border-blue-200 bg-blue-50 text-blue-700' : 'border-slate-200 bg-white text-slate-500'"
              >
                <Upload class="h-6 w-6" />
              </div>

              <div class="mt-3 text-center">
                <p class="text-sm font-medium text-slate-900">
                  <span v-if="!file">Drop file here</span>
                  <span v-else>Ready to upload</span>
                </p>
                <p class="mt-1 text-xs text-slate-500">
                  <span v-if="!file">or click to browse</span>
                  <span v-else class="truncate max-w-[22rem] inline-block">{{ file.name }}</span>
                </p>
              </div>

              <div class="mt-4 flex flex-wrap items-center justify-center gap-2">
                <span
                  class="inline-flex items-center rounded-full border border-slate-200 bg-white px-2.5 py-1 text-xs font-medium text-slate-700"
                >
                  Any file type
                </span>
                <span
                  class="inline-flex items-center rounded-full border border-slate-200 bg-white px-2.5 py-1 text-xs font-medium text-slate-700"
                >
                  Saved with uploader
                </span>
              </div>
            </label>

            <!-- Selected file + Buttons -->
            <div class="rounded-2xl border border-blue-200 bg-blue-50/50 p-4">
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
                    class="inline-flex items-center gap-2 rounded-xl bg-primary px-5 py-2.5 text-sm font-medium text-white hover:bg-primary-dark transition disabled:opacity-60"
                  >
                    <FileUp class="h-4 w-4" />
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

        <!-- RIGHT: Filters + Pagination -->
        <div class="lg:col-span-7">
          <div class="rounded-2xl border border-blue-200 bg-blue-50/40 p-4">
            <!-- Top row: Rows + Page + Prev/Next -->
            <div class="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
              <div class="flex flex-wrap items-center gap-2">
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

                <span class="text-xs text-slate-500">
                  Page {{ page }} <span v-if="count !== null">• Total {{ count }}</span>
                </span>
              </div>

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

            <!-- Filters grid -->
            <div class="mt-4 grid grid-cols-1 gap-3 md:grid-cols-12 md:items-end">
              <!-- Search -->
              <div class="md:col-span-6">
                <label class="block text-xs font-medium text-slate-700 mb-1">Search</label>
                <div class="flex gap-2">
                  <input
                    v-model.trim="q"
                    @keyup.enter="applyFilters"
                    type="text"
                    placeholder="Search file name / invoice no / uploaded by..."
                    class="w-full rounded-xl border border-blue-200 bg-white px-3 py-2 text-sm outline-none focus:ring-2 focus:ring-blue-300"
                  />
                  <button
                    type="button"
                    class="inline-flex items-center gap-2 rounded-xl bg-primary px-4 py-2 text-sm font-medium text-white hover:bg-primary-dark transition"
                    @click="applyFilters"
                  >
                    <Search class="h-4 w-4" />
                    Search
                  </button>
                </div>
              </div>

              <!-- From -->
              <div class="md:col-span-3">
                <label class="block text-xs font-medium text-slate-700 mb-1">From</label>
                <input
                  v-model="dateFrom"
                  type="date"
                  class="w-full rounded-xl border border-blue-200 bg-white px-3 py-2 text-sm outline-none focus:ring-2 focus:ring-blue-300"
                />
              </div>

              <!-- To -->
              <div class="md:col-span-3">
                <label class="block text-xs font-medium text-slate-700 mb-1">To</label>
                <input
                  v-model="dateTo"
                  type="date"
                  class="w-full rounded-xl border border-blue-200 bg-white px-3 py-2 text-sm outline-none focus:ring-2 focus:ring-blue-300"
                />
              </div>

              <!-- Clear -->
              <div class="md:col-span-12 flex justify-end">
                <button
                  type="button"
                  class="rounded-xl border border-blue-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-blue-50 transition"
                  @click="clearFilters"
                >
                  Clear Filters
                </button>
              </div>
            </div>

            <p class="mt-2 text-xs text-slate-500">
              Preview works for Excel: <span class="font-medium">.xlsx / .xls</span>
            </p>
          </div>
        </div>
      </div>
    </div>

    <!-- List -->
    <div class="rounded-2xl border border-blue-200 bg-white p-6 shadow-sm">
      <div v-if="loadingList" class="mt-4 text-sm text-slate-600">Loading...</div>

      <div v-else class="mt-4 overflow-x-auto">
        <table class="w-full text-sm table-fixed">
          <thead>
            <tr class="text-left text-slate-500">
              <th class="py-2 w-16">No</th>
              <th class="py-2 w-[28rem]">File Name</th>
              <th class="py-2 w-44">Uploaded By</th>
              <th class="py-2 w-56">Date</th>
              <th class="py-2 w-40 text-right">Actions</th>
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
                    title="Open file"
                  >
                    <ExternalLink class="h-4 w-4" />
                    Open
                  </a>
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
                  <!-- ✅ Preview -->
                  <button
                    v-if="row.file"
                    @click="openPreview(row)"
                    class="inline-flex items-center justify-center rounded-xl border border-blue-200 bg-white p-2 text-slate-700 hover:bg-blue-50 transition"
                    title="Preview"
                  >
                    <Eye class="h-4 w-4" />
                  </button>

                  <!-- Delete -->
                  <button
                    @click="confirmDelete(row)"
                    :disabled="deletingId === row.id"
                    class="inline-flex items-center justify-center rounded-xl border border-red-200 bg-red-50 p-2 text-red-700 hover:bg-red-100 transition disabled:opacity-50"
                    :title="deletingId === row.id ? 'Deleting...' : 'Delete'"
                  >
                    <Trash2 class="h-4 w-4" />
                  </button>
                </div>
              </td>
            </tr>

            <tr v-if="rows.length === 0">
              <td colspan="5" class="py-6 text-center text-slate-500">No files uploaded.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- ✅ Preview Modal -->
     <!-- ✅ Preview Modal (Headless UI) -->
<TransitionRoot as="template" :show="preview.open">
  <Dialog as="div" class="relative z-50" @close="closePreview">
    <!-- Backdrop -->
    <TransitionChild
      as="template"
      enter="ease-out duration-200"
      enter-from="opacity-0"
      enter-to="opacity-100"
      leave="ease-in duration-150"
      leave-from="opacity-100"
      leave-to="opacity-0"
    >
      <div class="fixed inset-0 bg-slate-900/40" />
    </TransitionChild>

    <!-- Panel wrapper -->
    <div class="fixed inset-0 overflow-y-auto">
      <div class="flex min-h-full items-center justify-center p-4">
        <TransitionChild
          as="template"
          enter="ease-out duration-200"
          enter-from="opacity-0 scale-95 translate-y-2"
          enter-to="opacity-100 scale-100 translate-y-0"
          leave="ease-in duration-150"
          leave-from="opacity-100 scale-100 translate-y-0"
          leave-to="opacity-0 scale-95 translate-y-2"
        >
          <DialogPanel
            class="w-full max-w-6xl overflow-hidden rounded-2xl bg-white border border-blue-200 shadow-xl"
          >
            <!-- Header -->
            <div class="flex items-center justify-between gap-3 px-4 py-3 bg-blue-50 border-b border-blue-200">
              <div class="min-w-0">
                <DialogTitle class="text-sm font-semibold text-slate-900 truncate">
                  Preview: {{ preview.title }}
                </DialogTitle>
                <p class="text-xs text-slate-500">
                  Sheet: {{ preview.sheetName || "-" }}
                </p>
              </div>

              <div class="flex items-center gap-2">
                <select
                  v-if="preview.sheets.length > 1"
                  v-model="preview.sheetName"
                  class="rounded-xl border border-blue-200 bg-white px-3 py-2 text-sm text-slate-700 outline-none focus:ring-2 focus:ring-blue-300"
                  @change="switchSheet"
                >
                  <option v-for="s in preview.sheets" :key="s" :value="s">
                    {{ s }}
                  </option>
                </select>

                <button
                  type="button"
                  class="inline-flex items-center gap-2 rounded-xl border border-blue-200 bg-white px-3 py-2 text-sm font-medium text-slate-700 hover:bg-blue-50 transition"
                  @click="closePreview"
                >
                  Close
                </button>
              </div>
            </div>

            <!-- Body -->
            <div class="p-4">
              <div v-if="preview.loading" class="text-sm text-slate-600">
                Loading preview...
              </div>

              <div
                v-else-if="preview.error"
                class="rounded-xl bg-red-50 border border-red-200 px-3 py-2 text-sm text-red-700"
              >
                {{ preview.error }}
              </div>

              <!-- Table preview -->
              <div v-else class="overflow-auto max-h-[70vh] border border-blue-100 rounded-xl">
                <table class="min-w-full text-sm">
                  <thead class="sticky top-0 bg-white border-b">
                    <tr>
                      <th
                        v-for="(h, i) in preview.headers"
                        :key="i"
                        class="text-left px-3 py-2 font-semibold text-slate-700 whitespace-nowrap"
                      >
                        {{ h }}
                      </th>
                    </tr>
                  </thead>

                  <tbody>
                    <tr v-for="(r, ri) in preview.rows" :key="ri" class="border-t">
                      <td
                        v-for="(h, ci) in preview.headers"
                        :key="ci"
                        class="px-3 py-2 text-slate-700 whitespace-nowrap"
                      >
                        {{ r[h] ?? "" }}
                      </td>
                    </tr>

                    <tr v-if="preview.rows.length === 0">
                      <td :colspan="preview.headers.length" class="px-3 py-6 text-center text-slate-500">
                        No data to preview.
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>

              <p class="mt-2 text-xs text-slate-500">
                Showing first {{ preview.limit }} rows for fast preview.
              </p>
            </div>
          </DialogPanel>
        </TransitionChild>
      </div>
    </div>
  </Dialog>
</TransitionRoot>

  </div>
</template>

<script>
import { ref, onMounted } from "vue";
import api from "../helper/api";
import {
  RefreshCw,
  Upload,
  FileUp,
  Trash2,
  ExternalLink,
  Search,
  Eye,
} from "lucide-vue-next";
import * as XLSX from "xlsx";
import {
  Dialog,
  DialogPanel,
  DialogTitle,
  TransitionChild,
  TransitionRoot,
} from "@headlessui/vue";

export default {
  components: { RefreshCw, Upload, FileUp, Trash2, ExternalLink, Search, Eye , Dialog, DialogPanel, DialogTitle, TransitionChild, TransitionRoot },

  setup() {
    // ✅ API endpoint
    const ENDPOINT = "invoice-fcr/"; // ex: "invoice-fcr/"

    const deletingId = ref(null);

    // upload
    const file = ref(null);
    const fileInput = ref(null);
    const uploading = ref(false);
    const uploadProgress = ref(0);
    const uploadError = ref("");
    const uploadSuccess = ref("");

    // list
    const rows = ref([]);
    const loadingList = ref(false);

    // pagination
    const page = ref(1);
    const pageSize = ref(50);
    const count = ref(null);
    const next = ref(null);
    const prev = ref(null);

    // filters
    const q = ref("");
    const dateFrom = ref("");
    const dateTo = ref("");

    // preview
    const preview = ref({
      open: false,
      loading: false,
      error: "",
      title: "",
      sheetName: "",
      sheets: [],
      headers: [],
      rows: [],
      limit: 200,
      workbook: null,
      row: null,
    });

    const BACKEND = api.defaults.baseURL.replace(/\/api\/?$/, "");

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

    const buildListUrl = () => {
      const params = new URLSearchParams();
      params.set("page", String(page.value));
      params.set("page_size", String(pageSize.value));

      if (q.value) params.set("search", q.value);
      if (dateFrom.value) params.set("from", dateFrom.value);
      if (dateTo.value) params.set("to", dateTo.value);

      return `${ENDPOINT}?${params.toString()}`;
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

    const applyFilters = () => {
      page.value = 1;
      loadList();
    };

    const clearFilters = () => {
      q.value = "";
      dateFrom.value = "";
      dateTo.value = "";
      page.value = 1;
      loadList();
    };

    // upload handlers
    const onFileChange = (e) => {
      uploadError.value = "";
      uploadSuccess.value = "";
      const f = e.target.files?.[0];
      if (!f) return;
      file.value = f;
    };

    const onDropFile = (e) => {
      uploadError.value = "";
      uploadSuccess.value = "";
      const f = e.dataTransfer?.files?.[0];
      if (!f) return;

      file.value = f;

      // keep input in sync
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
        uploadError.value = "Please select a file.";
        return;
      }

      uploading.value = true;

      try {
        const fd = new FormData();
        // ✅ backend should use field name "file"
        fd.append("file", file.value);

        await api.post(ENDPOINT, fd, {
          headers: { "Content-Type": "multipart/form-data" },
          onUploadProgress(e) {
            if (e.total) uploadProgress.value = Math.round((e.loaded * 100) / e.total);
          },
        });

        uploadSuccess.value = "Upload successful!";
        clearForm();
        page.value = 1;
        loadList();
      } catch (err) {
        uploadError.value =
          err.response?.data?.detail ||
          err.response?.data?.error ||
          "Upload failed. Please check backend field name and endpoint.";
      } finally {
        uploading.value = false;
      }
    };

    // delete
    const confirmDelete = async (row) => {
      const name = row.file_name || (row.file ? row.file.split("/").pop() : "this file");
      const ok = confirm(`Delete "${name}" ?`);
      if (!ok) return;

      deletingId.value = row.id;

      try {
        await api.delete(`${ENDPOINT}${row.id}/`);

        // fast UI remove
        rows.value = rows.value.filter((r) => r.id !== row.id);

        // if page empty go back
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

    // ✅ Preview helpers
    const closePreview = () => {
      preview.value.open = false;
      preview.value.loading = false;
      preview.value.error = "";
      preview.value.title = "";
      preview.value.sheetName = "";
      preview.value.sheets = [];
      preview.value.headers = [];
      preview.value.rows = [];
      preview.value.workbook = null;
      preview.value.row = null;
    };

    const buildPreviewTable = (sheetName) => {
      const wb = preview.value.workbook;
      if (!wb) return;

      const ws = wb.Sheets[sheetName];
      if (!ws) return;

      const json = XLSX.utils.sheet_to_json(ws, { defval: "" });

      // limit rows
      const limited = json.slice(0, preview.value.limit);

      // headers = union of keys
      const keys = new Set();
      limited.forEach((r) => Object.keys(r).forEach((k) => keys.add(k)));

      preview.value.headers = Array.from(keys);
      preview.value.rows = limited;
    };

    const switchSheet = () => {
      if (!preview.value.sheetName) return;
      buildPreviewTable(preview.value.sheetName);
    };

    const openPreview = async (row) => {
      const path = row.file;
      if (!path) return;

      preview.value.open = true;
      preview.value.loading = true;
      preview.value.error = "";
      preview.value.row = row;

      const filename = row.file_name || (path ? path.split("/").pop() : "file");
      preview.value.title = filename;

      try {
        const url = fullFileUrl(path);

        // fetch as arrayBuffer
        const res = await fetch(url);
        if (!res.ok) throw new Error("Failed to load file for preview");

        const buf = await res.arrayBuffer();
        const lower = String(filename).toLowerCase();

        if (lower.endsWith(".xlsx") || lower.endsWith(".xls")) {
          const wb = XLSX.read(buf, { type: "array" });

          preview.value.workbook = wb;
          preview.value.sheets = wb.SheetNames || [];
          preview.value.sheetName = preview.value.sheets[0] || "";

          if (!preview.value.sheetName) {
            preview.value.error = "No sheets found in this Excel file.";
            return;
          }

          buildPreviewTable(preview.value.sheetName);
        } else {
          preview.value.error =
            "Preview supports Excel (.xlsx/.xls) only. Please use Open to view this file.";
        }
      } catch (e) {
        preview.value.error = e?.message || "Preview failed.";
      } finally {
        preview.value.loading = false;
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
      clearFilters,

      // delete
      deletingId,
      confirmDelete,

      // preview
      preview,
      openPreview,
      closePreview,
      switchSheet,


    };
  },
};
</script>

<style scoped></style>
