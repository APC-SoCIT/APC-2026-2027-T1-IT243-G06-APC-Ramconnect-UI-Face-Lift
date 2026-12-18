<template>
  <div class="flex-1 flex flex-col min-w-0">
    <!-- Top Bar -->
    <header class="bg-white border-b border-slate-200 px-4 sm:px-8 py-4 sm:py-5">
      <h1 class="text-lg sm:text-2xl font-extrabold text-slate-900 tracking-tight">Application Forms Management</h1>
    </header>

    <!-- Main Body -->
    <main class="flex-1 p-4 sm:p-6 lg:p-8 space-y-6 overflow-y-auto">
      <!-- 2 KPI Metrics Cards -->
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 sm:gap-5">
        <div class="bg-white p-4 sm:p-5 rounded-2xl border border-slate-200 shadow-sm">
          <span class="text-[11px] text-slate-500 font-bold uppercase tracking-wider block">Total Applications</span>
          <span class="text-2xl sm:text-3xl font-black text-slate-900 mt-1.5 block">{{ stats.total_applications }}</span>
        </div>

        <div class="bg-white p-4 sm:p-5 rounded-2xl border border-amber-200 shadow-sm">
          <span class="text-[11px] text-amber-800 font-bold uppercase tracking-wider block">New / Submitted</span>
          <span class="text-2xl sm:text-3xl font-black text-amber-900 mt-1.5 block">{{ stats.submitted_applications }}</span>
        </div>
      </div>

      <!-- Application Forms Table Card -->
      <div class="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
        <!-- Card Header, Search Bar & Status Dropdown -->
        <div class="p-4 sm:p-6 border-b border-slate-100 space-y-4">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <h2 class="text-base sm:text-lg font-extrabold text-slate-900">Application Forms</h2>
          </div>

          <div class="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3">
            <!-- Search Bar -->
            <div class="relative w-full sm:w-80">
              <Search class="w-4 h-4 absolute left-3.5 top-2.5 text-slate-400" />
              <input
                type="text"
                v-model="searchQuery"
                @input="onSearchInput"
                placeholder="Search by Application Form ID, name, email, or course..."
                class="w-full text-xs bg-slate-50 border border-slate-300 rounded-lg pl-9 pr-3 py-2 text-slate-900 focus:bg-white focus:ring-2 focus:ring-apc-gold outline-none"
              />
            </div>

            <!-- Status Filter Dropdown -->
            <div class="flex items-center space-x-2">
              <label for="applicant-status-filter" class="text-xs font-semibold text-slate-600 shrink-0">Status:</label>
              <select
                id="applicant-status-filter"
                v-model="activeStatus"
                @change="onStatusChange"
                class="text-xs bg-slate-50 border border-slate-300 rounded-lg px-3 py-2 text-slate-900 font-medium focus:bg-white focus:ring-2 focus:ring-apc-gold outline-none"
              >
                <option value="All">All Statuses</option>
                <option value="Submitted">Submitted</option>
                <option value="Under Review">Under Review</option>
                <option value="Incomplete Dossier">Incomplete Dossier</option>
                <option value="Qualified">Qualified</option>
                <option value="Enrolled">Enrolled</option>
              </select>
            </div>
          </div>
        </div>

        <!-- Mobile Cards View (< sm) -->
        <div class="sm:hidden divide-y divide-slate-100">
          <div
            v-for="app in paginatedApplicants"
            :key="'m-app-' + app.appform_id"
            @click="openDossier(app)"
            class="p-4 space-y-2.5 hover:bg-amber-50/40 active:bg-amber-100/50 cursor-pointer transition-colors"
          >
            <div class="flex items-center justify-between gap-2">
              <span class="font-mono font-bold text-xs text-apc-navy bg-slate-100 px-2 py-0.5 rounded truncate">
                {{ app.appform_id }}
              </span>
              <StatusBadge :status="app.status" />
            </div>

            <div>
              <h4 class="font-bold text-sm text-slate-900">{{ app.first_name }} {{ app.last_name }}</h4>
              <p class="text-xs text-slate-500">{{ app.email }} • {{ app.entry_status }}</p>
            </div>

            <div class="p-2.5 bg-slate-50 rounded-lg border border-slate-100 text-xs">
              <span class="font-bold text-apc-navy block">{{ app.course_id }}</span>
              <span class="text-[11px] text-slate-600 block truncate">{{ app.course_name }}</span>
            </div>

            <div class="flex items-center justify-between pt-1">
              <span class="text-[11px] text-slate-400 truncate max-w-[180px]">{{ app.prev_school || 'School unlisted' }}</span>
              <button
                type="button"
                @click.stop="openDossier(app)"
                class="font-bold text-xs text-apc-navy hover:text-apc-goldDark bg-slate-100 px-3 py-1 rounded-md"
              >
                Evaluate →
              </button>
            </div>
          </div>

          <div v-if="!paginatedApplicants.length" class="p-8 text-center text-xs text-slate-400">
            No applications found matching this filter.
          </div>
        </div>

        <!-- Desktop / Tablet Table View (sm+) -->
        <div class="hidden sm:block overflow-x-auto">
          <table class="w-full text-left border-collapse text-xs">
            <thead>
              <tr class="border-b border-slate-200 text-slate-500 font-bold uppercase tracking-wider text-[11px]">
                <th class="px-5 py-3.5">Application Form ID</th>
                <th class="px-5 py-3.5">Applicant Name</th>
                <th class="px-5 py-3.5">Program / Track</th>
                <th class="px-5 py-3.5">Entry Status</th>
                <th class="px-5 py-3.5">Previous School</th>
                <th class="px-5 py-3.5">Status</th>
                <th class="px-5 py-3.5 text-right">Actions</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-slate-100">
              <tr
                v-for="app in paginatedApplicants"
                :key="app.appform_id"
                @click="openDossier(app)"
                class="hover:bg-amber-50/40 cursor-pointer transition-colors"
              >
                <td class="px-5 py-4 font-mono font-bold text-apc-navy">
                  {{ app.appform_id }}
                </td>
                <td class="px-5 py-4">
                  <span class="font-bold text-slate-900 block">{{ app.first_name }} {{ app.last_name }}</span>
                  <span class="text-[11px] text-slate-500">{{ app.email }}</span>
                </td>
                <td class="px-5 py-4">
                  <span class="font-bold text-apc-navy block">{{ app.course_id }}</span>
                  <span class="text-[11px] text-slate-500 truncate max-w-[200px] block">{{ app.course_name }}</span>
                </td>
                <td class="px-5 py-4 text-slate-700">
                  {{ app.entry_status }}
                </td>
                <td class="px-5 py-4 text-slate-600 truncate max-w-[180px]">
                  {{ app.prev_school || 'N/A' }}
                </td>
                <td class="px-5 py-4">
                  <StatusBadge :status="app.status" />
                </td>
                <td class="px-5 py-4 text-right">
                  <button
                    type="button"
                    @click.stop="openDossier(app)"
                    class="text-xs font-bold text-apc-navy hover:text-apc-goldDark bg-white hover:bg-slate-50 px-3.5 py-1.5 rounded-lg border border-slate-200 shadow-sm transition-colors"
                  >
                    Evaluate Dossier
                  </button>
                </td>
              </tr>
              <tr v-if="!paginatedApplicants.length">
                <td colspan="7" class="p-8 text-center text-slate-400">
                  No applications found matching this search or filter.
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- Pagination Bar -->
        <div
          v-if="applicants.length > 0"
          class="px-4 sm:px-6 py-3.5 border-t border-slate-100 bg-slate-50/50 flex flex-col sm:flex-row items-center justify-between gap-3 text-xs"
        >
          <span class="text-slate-500">
            Showing <strong class="text-slate-800">{{ pageStart }}</strong>–<strong class="text-slate-800">{{ pageEnd }}</strong> of <strong class="text-slate-800">{{ applicants.length }}</strong>
          </span>

          <div class="flex items-center space-x-1.5">
            <button
              type="button"
              :disabled="currentPage <= 1"
              @click="currentPage--"
              class="px-3 py-1.5 rounded-lg border border-slate-200 bg-white text-slate-700 font-semibold hover:bg-slate-100 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
            >
              Previous
            </button>
            <button
              v-for="p in totalPages"
              :key="p"
              type="button"
              @click="currentPage = p"
              :class="currentPage === p
                ? 'bg-apc-navy text-white border-apc-navy font-bold'
                : 'bg-white text-slate-700 border-slate-200 hover:bg-slate-100'"
              class="px-3 py-1.5 rounded-lg border text-xs transition-colors"
            >
              {{ p }}
            </button>
            <button
              type="button"
              :disabled="currentPage >= totalPages"
              @click="currentPage++"
              class="px-3 py-1.5 rounded-lg border border-slate-200 bg-white text-slate-700 font-semibold hover:bg-slate-100 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
            >
              Next
            </button>
          </div>
        </div>
      </div>
    </main>

    <!-- Applicant Dossier Drawer Component -->
    <ApplicantDossierDrawer
      v-if="selectedApplicant"
      :applicant="selectedApplicant"
      @close="selectedApplicant = null"
      @status-updated="handleDossierUpdated"
      @application-updated="handleApplicationUpdated"
    />
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import StatusBadge from '../common/StatusBadge.vue';
import ApplicantDossierDrawer from './ApplicantDossierDrawer.vue';
import { api } from '../../api/client';
import { Search } from 'lucide-vue-next';

const applicants = ref([]);
const searchQuery = ref('');
const activeStatus = ref('All');
const currentPage = ref(1);
const pageSize = 8;
const selectedApplicant = ref(null);
const stats = ref({
  total_applications: 0,
  submitted_applications: 0,
  qualified_applications: 0,
  enrolled_applications: 0
});

const totalPages = computed(() => Math.max(1, Math.ceil(applicants.value.length / pageSize)));

const paginatedApplicants = computed(() => {
  const start = (currentPage.value - 1) * pageSize;
  return applicants.value.slice(start, start + pageSize);
});

const pageStart = computed(() => (currentPage.value - 1) * pageSize + 1);
const pageEnd = computed(() => Math.min(currentPage.value * pageSize, applicants.value.length));

onMounted(() => {
  loadApplicants();
  loadStats();
});

async function loadApplicants() {
  applicants.value = await api.getApplicants(searchQuery.value, activeStatus.value);
  if (currentPage.value > totalPages.value) {
    currentPage.value = totalPages.value;
  }
}

async function loadStats() {
  const allApps = await api.getApplicants('', 'All');
  stats.value = {
    total_applications: allApps.length,
    submitted_applications: allApps.filter(a => a.status === 'Submitted').length,
    qualified_applications: allApps.filter(a => a.status === 'Qualified').length,
    enrolled_applications: allApps.filter(a => a.status === 'Enrolled').length
  };
}

async function onSearchInput() {
  currentPage.value = 1;
  await loadApplicants();
}

async function onStatusChange() {
  currentPage.value = 1;
  await loadApplicants();
}

function openDossier(app) {
  selectedApplicant.value = app;
}

async function handleDossierUpdated({ appform_id, status, officer_notes }) {
  try {
    const res = await api.updateApplicantStatus(appform_id, status, officer_notes);
    if (selectedApplicant.value && selectedApplicant.value.appform_id === appform_id) {
      if (res?.application) {
        selectedApplicant.value = res.application;
      } else {
        selectedApplicant.value.status = status;
        selectedApplicant.value.officer_notes = officer_notes;
      }
    }
    await loadApplicants();
    await loadStats();
    alert('Dossier evaluation saved!');
  } catch (e) {
    alert(e.message || 'Failed to update applicant status.');
  }
}

async function handleApplicationUpdated({ appform_id, payload }) {
  try {
    const res = await api.updateApplicantDossier(appform_id, payload);
    if (res?.application && selectedApplicant.value?.appform_id === appform_id) {
      selectedApplicant.value = res.application;
    }
    await loadApplicants();
    await loadStats();
    alert('Application details updated!');
  } catch (e) {
    alert(e.message || 'Failed to update application details.');
  }
}
</script>
