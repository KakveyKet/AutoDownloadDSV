<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex flex-col gap-3 md:flex-row md:items-start md:justify-between">
      <div>
        <h2 class="text-lg font-semibold text-slate-900">Dashboard</h2>
      </div>

      <button
        type="button"
        class="rounded-xl border border-blue-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-blue-50 transition"
        @click="loadSummary"
      >
        Refresh
      </button>
    </div>

    <!-- Error -->
    <div
      v-if="error"
      class="rounded-xl bg-red-50 border border-red-200 px-3 py-2 text-sm text-red-700"
    >
      {{ error }}
    </div>

    <!-- Loading -->
    <div v-if="loading" class="text-sm text-slate-600">Loading...</div>

    <!-- Cards -->
    <div v-else class="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
      <!-- Total Users -->
      <div class="rounded-2xl border border-blue-200 bg-white p-5 shadow-sm">
        <div class="flex items-start justify-between gap-3">
          <div>
            <p class="text-xs font-medium text-slate-500">Total Users</p>
            <p class="mt-2 text-2xl font-semibold text-slate-900">{{ summary.total_users }}</p>
          </div>
          <div class="h-10 w-10 rounded-2xl border border-blue-200 bg-blue-50 flex items-center justify-center text-blue-700">
            <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" viewBox="0 0 24 24" fill="none"
              stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2" />
              <circle cx="9" cy="7" r="4" />
              <path d="M23 21v-2a4 4 0 0 0-3-3.87" />
              <path d="M16 3.13a4 4 0 0 1 0 7.75" />
            </svg>
          </div>
        </div>
      </div>

      <!-- Total Forwarders -->
      <div class="rounded-2xl border border-blue-200 bg-white p-5 shadow-sm">
        <div class="flex items-start justify-between gap-3">
          <div>
            <p class="text-xs font-medium text-slate-500">Total Forwarders</p>
            <p class="mt-2 text-2xl font-semibold text-slate-900">{{ summary.total_forwarders }}</p>
          </div>
          <div class="h-10 w-10 rounded-2xl border border-blue-200 bg-blue-50 flex items-center justify-center text-blue-700">
            <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" viewBox="0 0 24 24" fill="none"
              stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M10 17h4V5H2v12h3" />
              <path d="M14 17h1a3 3 0 0 0 3-3v-3h-4" />
              <path d="M18 8h2l2 3v3h-4" />
              <circle cx="7.5" cy="17.5" r="1.5" />
              <circle cx="17.5" cy="17.5" r="1.5" />
            </svg>
          </div>
        </div>
      </div>

      <!-- Total FCR -->
      <div class="rounded-2xl border border-blue-200 bg-white p-5 shadow-sm">
        <div class="flex items-start justify-between gap-3">
          <div>
            <p class="text-xs font-medium text-slate-500">Total FCR Uploaded</p>
            <p class="mt-2 text-2xl font-semibold text-slate-900">{{ summary.total_fcr }}</p>
          </div>
          <div class="h-10 w-10 rounded-2xl border border-blue-200 bg-blue-50 flex items-center justify-center text-blue-700">
            <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" viewBox="0 0 24 24" fill="none"
              stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
              <path d="M14 2v6h6" />
            </svg>
          </div>
        </div>
      </div>

      <!-- Avg INV / FCR -->
      <div class="rounded-2xl border border-blue-200 bg-white p-5 shadow-sm">
        <div class="flex items-start justify-between gap-3">
          <div>
            <p class="text-xs font-medium text-slate-500">INV Numbers / FCR (Avg)</p>
            <p class="mt-2 text-2xl font-semibold text-slate-900">{{ summary.avg_inv_per_fcr }}</p>
            <p class="mt-1 text-xs text-slate-500">Total INV: {{ summary.total_inv_numbers }}</p>
          </div>
          <div class="h-10 w-10 rounded-2xl border border-blue-200 bg-blue-50 flex items-center justify-center text-blue-700">
            <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" viewBox="0 0 24 24" fill="none"
              stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M4 9h16" />
              <path d="M4 15h16" />
              <path d="M10 3 8 21" />
              <path d="M16 3l-2 18" />
            </svg>
          </div>
        </div>
      </div>
    </div>

    <!-- ✅ Quick Actions: 2 cards -->
    <div class="grid grid-cols-1 gap-4 lg:grid-cols-2">
      <!-- Quick Upload FCR (PDF) -->
      <div class="rounded-2xl border border-blue-200 bg-white p-6 shadow-sm">
        <div class="flex items-start justify-between gap-4">
          <div>
            <h3 class="text-sm font-semibold text-slate-900">Quick Upload FCR</h3>
            <p class="mt-1 text-xs text-slate-500">Upload PDF without leaving dashboard</p>
          </div>

          <button v-if="quickFcr.file" class="text-xs text-red-600 hover:underline" @click="clearQuickFcr">
            Clear
          </button>
        </div>

        <div v-if="quickFcr.error" class="mt-4 rounded-xl bg-red-50 border border-red-200 px-3 py-2 text-sm text-red-700">
          {{ quickFcr.error }}
        </div>
        <div v-if="quickFcr.success" class="mt-4 rounded-xl bg-green-50 border border-green-200 px-3 py-2 text-sm text-green-700">
          {{ quickFcr.success }}
        </div>

        <label
          class="mt-4 flex cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed p-6 transition"
          :class="quickFcr.uploading
            ? 'border-blue-200 bg-blue-50/50 cursor-not-allowed'
            : 'border-slate-200 bg-slate-50 hover:border-blue-300 hover:bg-blue-50/40'"
        >
          <input
            ref="quickFcrInput"
            type="file"
            accept="application/pdf"
            class="sr-only"
            :disabled="quickFcr.uploading"
            @change="onQuickFcrChange"
          />

          <div class="h-10 w-10 rounded-xl border border-blue-200 bg-blue-50 flex items-center justify-center text-blue-700">
            <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" viewBox="0 0 24 24" fill="none"
              stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M12 5v14" />
              <path d="M5 12h14" />
            </svg>
          </div>

          <p class="mt-3 text-sm font-medium text-slate-900">
            {{ quickFcr.file ? "Ready to upload" : "Click to select PDF" }}
          </p>
          <p class="mt-1 text-xs text-slate-500 truncate max-w-md">
            {{ quickFcr.file?.name || "PDF only" }}
          </p>
        </label>

        <div class="mt-4 flex justify-end gap-2">
          <button
            type="button"
            class="rounded-xl border border-blue-200 bg-white px-4 py-2 text-sm text-slate-700 hover:bg-blue-50 transition"
            :disabled="quickFcr.uploading"
            @click="clearQuickFcr"
          >
            Reset
          </button>

          <button
            type="button"
            class="rounded-xl bg-primary px-4 py-2 text-sm font-medium text-white hover:bg-primary-dark transition disabled:opacity-60"
            :disabled="!quickFcr.file || quickFcr.uploading"
            @click="submitQuickFcr"
          >
            <span v-if="!quickFcr.uploading">Upload</span>
            <span v-else>Uploading...</span>
          </button>
        </div>

        <div v-if="quickFcr.uploading" class="mt-4">
          <div class="flex justify-between text-xs text-slate-600 mb-1">
            <span>Uploading...</span>
            <span>{{ quickFcr.progress }}%</span>
          </div>
          <div class="h-2 w-full bg-blue-100 rounded-full overflow-hidden">
            <div class="h-full bg-primary transition-all" :style="{ width: quickFcr.progress + '%' }"></div>
          </div>
        </div>
      </div>

      <!-- ✅ Quick Upload Invoice-FCR (Excel/CSV) -->
      <div class="rounded-2xl border border-blue-200 bg-white p-6 shadow-sm">
        <div class="flex items-start justify-between gap-4">
          <div>
            <h3 class="text-sm font-semibold text-slate-900">Quick Upload Invoice-FCR</h3>
            <p class="mt-1 text-xs text-slate-500">Upload Excel/CSV invoice file without leaving dashboard</p>
          </div>

          <button v-if="quickInv.file" class="text-xs text-red-600 hover:underline" @click="clearQuickInv">
            Clear
          </button>
        </div>

        <div v-if="quickInv.error" class="mt-4 rounded-xl bg-red-50 border border-red-200 px-3 py-2 text-sm text-red-700">
          {{ quickInv.error }}
        </div>
        <div v-if="quickInv.success" class="mt-4 rounded-xl bg-green-50 border border-green-200 px-3 py-2 text-sm text-green-700">
          {{ quickInv.success }}
        </div>

        <label
          class="mt-4 flex cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed p-6 transition"
          :class="quickInv.uploading
            ? 'border-blue-200 bg-blue-50/50 cursor-not-allowed'
            : 'border-slate-200 bg-slate-50 hover:border-blue-300 hover:bg-blue-50/40'"
        >
          <input
            ref="quickInvInput"
            type="file"
            accept=".xlsx,.xls,.csv,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,application/vnd.ms-excel,text/csv"
            class="sr-only"
            :disabled="quickInv.uploading"
            @change="onQuickInvChange"
          />

          <div class="h-10 w-10 rounded-xl border border-blue-200 bg-blue-50 flex items-center justify-center text-blue-700">
            <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" viewBox="0 0 24 24" fill="none"
              stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M4 4h16v16H4z" />
              <path d="M8 4v16" />
              <path d="M4 8h16" />
            </svg>
          </div>

          <p class="mt-3 text-sm font-medium text-slate-900">
            {{ quickInv.file ? "Ready to upload" : "Click to select Excel/CSV" }}
          </p>
          <p class="mt-1 text-xs text-slate-500 truncate max-w-md">
            {{ quickInv.file?.name || "XLSX / XLS / CSV" }}
          </p>
        </label>

        <div class="mt-4 flex justify-end gap-2">
          <button
            type="button"
            class="rounded-xl border border-blue-200 bg-white px-4 py-2 text-sm text-slate-700 hover:bg-blue-50 transition"
            :disabled="quickInv.uploading"
            @click="clearQuickInv"
          >
            Reset
          </button>

          <button
            type="button"
            class="rounded-xl bg-primary px-4 py-2 text-sm font-medium text-white hover:bg-primary-dark transition disabled:opacity-60"
            :disabled="!quickInv.file || quickInv.uploading"
            @click="submitQuickInv"
          >
            <span v-if="!quickInv.uploading">Upload</span>
            <span v-else>Uploading...</span>
          </button>
        </div>

        <div v-if="quickInv.uploading" class="mt-4">
          <div class="flex justify-between text-xs text-slate-600 mb-1">
            <span>Uploading...</span>
            <span>{{ quickInv.progress }}%</span>
          </div>
          <div class="h-2 w-full bg-blue-100 rounded-full overflow-hidden">
            <div class="h-full bg-primary transition-all" :style="{ width: quickInv.progress + '%' }"></div>
          </div>
        </div>

        <!-- <p class="mt-3 text-xs text-slate-500">
          Backend should accept <code class="px-1 rounded bg-slate-50 border">file</code> field on
          <code class="px-1 rounded bg-slate-50 border">POST /api/invoice-fcr/</code>.
        </p> -->
      </div>
    </div>
  </div>
</template>

<script>
import { ref, reactive, onMounted } from "vue";
import api from "../helper/api";
import { useToast } from "vue-toastification";

export default {
  setup() {
    const toast = useToast();

    const loading = ref(false);
    const error = ref("");

    // ✅ Summary
    const summary = reactive({
      total_users: 0,
      total_forwarders: 0,
      total_fcr: 0,
      avg_inv_per_fcr: 0,
      total_inv_numbers: 0,
    });

    const loadSummary = async () => {
      loading.value = true;
      error.value = "";
      try {
        const res = await api.get("dashboard/summary/");
        summary.total_users = res.data.total_users ?? 0;
        summary.total_forwarders = res.data.total_forwarders ?? 0;
        summary.total_fcr = res.data.total_fcr ?? 0;
        summary.avg_inv_per_fcr = res.data.avg_inv_per_fcr ?? 0;
        summary.total_inv_numbers = res.data.total_inv_numbers ?? 0;
      } catch (e) {
        const status = e.response?.status;
        if (status === 401) error.value = "401 Unauthorized — login/token missing.";
        else if (status === 404) error.value = "404 Not Found — endpoint URL is wrong. Must be /api/dashboard/summary/";
        else error.value = e.response?.data?.detail || "Failed to load dashboard summary.";
      } finally {
        loading.value = false;
      }
    };

    // =========================
    // ✅ Quick Upload FCR (PDF)
    // =========================
    const quickFcr = reactive({
      file: null,
      uploading: false,
      progress: 0,
      error: "",
      success: "",
    });

    const quickFcrInput = ref(null);

    const onQuickFcrChange = (e) => {
      quickFcr.error = "";
      quickFcr.success = "";
      const f = e.target.files?.[0];
      if (!f) return;

      if (f.type !== "application/pdf") {
        quickFcr.error = "Only PDF files allowed.";
        clearQuickFcr();
        return;
      }

      quickFcr.file = f;
    };

    const clearQuickFcr = () => {
      quickFcr.file = null;
      quickFcr.progress = 0;
      quickFcr.error = "";
      quickFcr.success = "";
      if (quickFcrInput.value) quickFcrInput.value.value = "";
    };

    const submitQuickFcr = async () => {
      quickFcr.error = "";
      quickFcr.success = "";

      if (!quickFcr.file) {
        quickFcr.error = "Please select a PDF file.";
        return;
      }

      quickFcr.uploading = true;

      try {
        const fd = new FormData();
        fd.append("file", quickFcr.file);

        await api.post("fcr/", fd, {
          headers: { "Content-Type": "multipart/form-data" },
          onUploadProgress(e) {
            if (e.total) quickFcr.progress = Math.round((e.loaded * 100) / e.total);
          },
        });

        toast.success("FCR uploaded successfully!");
        quickFcr.success = "Upload successful!";
        clearQuickFcr();

        await loadSummary();
      } catch (err) {
        quickFcr.error = err.response?.data?.detail || err.response?.data?.error || "Upload failed.";
        toast.error(quickFcr.error);
      } finally {
        quickFcr.uploading = false;
      }
    };

    // ======================================
    // ✅ Quick Upload Invoice-FCR (Excel/CSV)
    // ======================================
    const quickInv = reactive({
      file: null,
      uploading: false,
      progress: 0,
      error: "",
      success: "",
    });

    const quickInvInput = ref(null);

    const isExcelOrCsv = (f) => {
      const name = (f?.name || "").toLowerCase();
      return (
        name.endsWith(".xlsx") ||
        name.endsWith(".xls") ||
        name.endsWith(".csv") ||
        f.type.includes("spreadsheet") ||
        f.type.includes("excel") ||
        f.type.includes("csv")
      );
    };

    const onQuickInvChange = (e) => {
      quickInv.error = "";
      quickInv.success = "";

      const f = e.target.files?.[0];
      if (!f) return;

      if (!isExcelOrCsv(f)) {
        quickInv.error = "Only Excel (.xlsx/.xls) or CSV (.csv) files allowed.";
        clearQuickInv();
        return;
      }

      quickInv.file = f;
    };

    const clearQuickInv = () => {
      quickInv.file = null;
      quickInv.progress = 0;
      quickInv.error = "";
      quickInv.success = "";
      if (quickInvInput.value) quickInvInput.value.value = "";
    };

    const submitQuickInv = async () => {
      quickInv.error = "";
      quickInv.success = "";

      if (!quickInv.file) {
        quickInv.error = "Please select an Excel/CSV file.";
        return;
      }

      quickInv.uploading = true;

      try {
        const fd = new FormData();
        // ✅ backend should use field name "file"
        fd.append("file", quickInv.file);

        await api.post("invoice-fcr/", fd, {
          headers: { "Content-Type": "multipart/form-data" },
          onUploadProgress(e) {
            if (e.total) quickInv.progress = Math.round((e.loaded * 100) / e.total);
          },
        });

        toast.success("Invoice-FCR uploaded successfully!");
        quickInv.success = "Upload successful!";
        clearQuickInv();

        await loadSummary();
      } catch (err) {
        quickInv.error =
          err.response?.data?.detail ||
          err.response?.data?.error ||
          "Upload failed. Check endpoint and backend field name.";
        toast.error(quickInv.error);
      } finally {
        quickInv.uploading = false;
      }
    };

    onMounted(loadSummary);

    return {
      loading,
      error,
      summary,
      loadSummary,

      // FCR quick upload
      quickFcr,
      quickFcrInput,
      onQuickFcrChange,
      clearQuickFcr,
      submitQuickFcr,

      // Invoice quick upload
      quickInv,
      quickInvInput,
      onQuickInvChange,
      clearQuickInv,
      submitQuickInv,
    };
  },
};
</script>

<style scoped></style>
