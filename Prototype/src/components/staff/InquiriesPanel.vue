<template>
  <div class="flex-1 flex flex-col min-w-0">
    <!-- Top Bar -->
    <header class="bg-white border-b border-slate-200 px-4 sm:px-8 py-4 sm:py-5">
      <h1 class="text-lg sm:text-2xl font-extrabold text-slate-900 tracking-tight">Inquiry Management</h1>
    </header>

    <!-- Main Body -->
    <main class="flex-1 p-4 sm:p-6 lg:p-8 space-y-6 overflow-y-auto">
      <!-- 4 KPI Metrics Cards -->
      <div class="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-5">
        <div class="bg-white p-4 sm:p-5 rounded-2xl border border-slate-200 shadow-sm">
          <span class="text-[11px] text-slate-500 font-bold uppercase tracking-wider block">Total Inquiries</span>
          <span class="text-2xl sm:text-3xl font-black text-slate-900 mt-1.5 block">{{ stats.total_inquiries }}</span>
        </div>

        <div class="bg-white p-4 sm:p-5 rounded-2xl border border-amber-200 shadow-sm">
          <span class="text-[11px] text-amber-800 font-bold uppercase tracking-wider block">New / Unhandled</span>
          <span class="text-2xl sm:text-3xl font-black text-amber-900 mt-1.5 block">{{ stats.new_inquiries }}</span>
        </div>

        <div class="bg-white p-4 sm:p-5 rounded-2xl border border-slate-200 shadow-sm">
          <span class="text-[11px] text-slate-600 font-bold tracking-wide block">Onsite Consultation</span>
          <span class="text-2xl sm:text-3xl font-black text-slate-900 mt-1.5 block">{{ stats.onsite_inquiries }}</span>
        </div>

        <div class="bg-white p-4 sm:p-5 rounded-2xl border border-slate-200 shadow-sm">
          <span class="text-[11px] text-purple-700 font-bold tracking-wide block">Online Consultation</span>
          <span class="text-2xl sm:text-3xl font-black text-purple-800 mt-1.5 block">{{ stats.online_inquiries }}</span>
        </div>
      </div>

      <!-- Inquiries Table Card -->
      <div class="bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
        <!-- Card Header, Search Bar & Status Dropdown -->
        <div class="p-4 sm:p-6 border-b border-slate-100 space-y-4">
          <div class="flex flex-wrap items-center justify-between gap-2">
            <h2 class="text-base sm:text-lg font-extrabold text-slate-900">Inquiries</h2>
          </div>

          <div class="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3">
            <!-- Search by Inquiry ID -->
            <div class="relative w-full sm:w-80">
              <Search class="w-4 h-4 absolute left-3.5 top-2.5 text-slate-400" />
              <input
                type="text"
                v-model="searchQuery"
                placeholder="Search by Inquiry ID..."
                class="w-full text-xs bg-slate-50 border border-slate-300 rounded-lg pl-9 pr-3 py-2 text-slate-900 focus:bg-white focus:ring-2 focus:ring-apc-gold outline-none"
              />
            </div>

            <!-- Status Filter Dropdown -->
            <div class="flex items-center space-x-2">
              <label for="inquiry-status-filter" class="text-xs font-semibold text-slate-600 shrink-0">Status:</label>
              <select
                id="inquiry-status-filter"
                v-model="activeStatus"
                @change="onStatusChange"
                class="text-xs bg-slate-50 border border-slate-300 rounded-lg px-3 py-2 text-slate-900 font-medium focus:bg-white focus:ring-2 focus:ring-apc-gold outline-none"
              >
                <option value="All">All Statuses</option>
                <option value="New">New</option>
                <option value="Contacted">Contacted</option>
                <option value="Scheduled">Scheduled</option>
                <option value="Closed">Closed</option>
              </select>
            </div>
          </div>
        </div>

        <!-- Mobile Cards View (< sm) -->
        <div class="sm:hidden divide-y divide-slate-100">
          <div
            v-for="inq in paginatedInquiries"
            :key="'m-' + inq.inquiry_id"
            @click="openInquiry(inq)"
            class="p-4 space-y-2 hover:bg-amber-50/40 active:bg-amber-100/50 cursor-pointer transition-colors"
          >
            <div class="flex items-center justify-between gap-2">
              <span class="font-mono font-bold text-xs text-apc-navy bg-slate-100 px-2 py-0.5 rounded truncate">
                {{ inq.inquiry_id }}
              </span>
              <StatusBadge :status="inq.status" />
            </div>

            <div>
              <h4 class="font-bold text-sm text-slate-900">{{ inq.first_name }} {{ inq.last_name }}</h4>
              <p class="text-xs text-slate-500">{{ inq.email }} • {{ inq.mobile }}</p>
              <p class="text-[11px] text-slate-500 mt-0.5">Meeting Date: <strong class="text-slate-700">{{ inq.preferred_date || 'Not set' }}</strong></p>
            </div>

            <div class="flex items-center justify-between pt-1 text-xs">
              <span class="font-semibold text-apc-navy bg-amber-50 px-2 py-0.5 rounded border border-amber-200">
                {{ inq.program_interest || 'General' }}
              </span>
              <button
                type="button"
                @click.stop="openInquiry(inq)"
                class="font-bold text-xs text-apc-navy hover:text-apc-goldDark bg-slate-100 px-3 py-1 rounded-md"
              >
                Open CRM
              </button>
            </div>
          </div>

          <div v-if="!paginatedInquiries.length" class="p-8 text-center text-xs text-slate-400">
            No inquiries found matching this filter.
          </div>
        </div>

        <!-- Desktop / Tablet Table View (sm+) -->
        <div class="hidden sm:block overflow-x-auto">
          <table class="w-full text-left border-collapse text-xs">
            <thead>
              <tr class="border-b border-slate-200 text-slate-500 font-bold uppercase tracking-wider text-[11px]">
                <th class="px-5 py-3.5">Inquiry ID</th>
                <th class="px-5 py-3.5">Applicant Name</th>
                <th class="px-5 py-3.5">Program Interest</th>
                <th class="px-5 py-3.5">Contact</th>
                <th class="px-5 py-3.5">Consultation Mode</th>
                <th class="px-5 py-3.5">Meeting Date</th>
                <th class="px-5 py-3.5">Status</th>
                <th class="px-5 py-3.5 text-right">Actions</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-slate-100">
              <tr
                v-for="inq in paginatedInquiries"
                :key="inq.inquiry_id"
                @click="openInquiry(inq)"
                class="hover:bg-amber-50/40 cursor-pointer transition-colors"
              >
                <td class="px-5 py-4 font-mono font-bold text-apc-navy">
                  {{ inq.inquiry_id }}
                </td>
                <td class="px-5 py-4">
                  <span class="font-bold text-slate-900 block">{{ inq.first_name }} {{ inq.last_name }}</span>
                  <span class="text-[11px] text-slate-500">{{ inq.email }}</span>
                </td>
                <td class="px-5 py-4 font-semibold text-slate-800">
                  {{ inq.program_interest || 'General' }}
                </td>
                <td class="px-5 py-4 text-slate-600">
                  {{ inq.mobile }}
                </td>
                <td class="px-5 py-4 capitalize">
                  <span class="px-2.5 py-1 rounded-md bg-slate-100 text-slate-700 font-medium text-[11px]">
                    {{ inq.visit_mode }}
                  </span>
                </td>
                <td class="px-5 py-4 text-slate-600 font-medium">
                  {{ inq.preferred_date || '—' }}
                </td>
                <td class="px-5 py-4">
                  <StatusBadge :status="inq.status" />
                </td>
                <td class="px-5 py-4 text-right">
                  <button
                    type="button"
                    @click.stop="openInquiry(inq)"
                    class="text-xs font-bold text-apc-navy hover:text-apc-goldDark bg-white hover:bg-slate-50 px-3.5 py-1.5 rounded-lg border border-slate-200 shadow-sm transition-colors"
                  >
                    Open CRM
                  </button>
                </td>
              </tr>
              <tr v-if="!paginatedInquiries.length">
                <td colspan="8" class="p-8 text-center text-slate-400">
                  No inquiries found matching this filter.
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- Pagination Bar -->
        <div
          v-if="filteredInquiries.length > 0"
          class="px-4 sm:px-6 py-3.5 border-t border-slate-100 bg-slate-50/50 flex flex-col sm:flex-row items-center justify-between gap-3 text-xs"
        >
          <span class="text-slate-500">
            Showing <strong class="text-slate-800">{{ pageStart }}</strong>–<strong class="text-slate-800">{{ pageEnd }}</strong> of <strong class="text-slate-800">{{ filteredInquiries.length }}</strong>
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

    <!-- Slide-over CRM Drawer Component -->
    <InquiryDrawer
      v-if="selectedInquiry"
      :inquiry="selectedInquiry"
      @close="selectedInquiry = null"
      @status-updated="handleStatusUpdated"
      @note-added="handleNoteAdded"
    />
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue';
import StatusBadge from '../common/StatusBadge.vue';
import InquiryDrawer from './InquiryDrawer.vue';
import { api } from '../../api/client';
import { Search } from 'lucide-vue-next';

const inquiries = ref([]);
const activeStatus = ref('All');
const searchQuery = ref('');
const currentPage = ref(1);
const pageSize = 8;
const selectedInquiry = ref(null);
const stats = ref({
  total_inquiries: 0,
  new_inquiries: 0,
  onsite_inquiries: 0,
  online_inquiries: 0
});

const filteredInquiries = computed(() => {
  const q = searchQuery.value.trim().toLowerCase();
  if (!q) return inquiries.value;
  return inquiries.value.filter(i =>
    String(i.inquiry_id || '').toLowerCase().includes(q)
  );
});

const totalPages = computed(() => Math.max(1, Math.ceil(filteredInquiries.value.length / pageSize)));

const paginatedInquiries = computed(() => {
  const start = (currentPage.value - 1) * pageSize;
  return filteredInquiries.value.slice(start, start + pageSize);
});

const pageStart = computed(() => (currentPage.value - 1) * pageSize + 1);
const pageEnd = computed(() => Math.min(currentPage.value * pageSize, filteredInquiries.value.length));

watch(searchQuery, () => {
  currentPage.value = 1;
});

onMounted(() => {
  loadInquiries();
  loadStats();
});

async function loadInquiries() {
  inquiries.value = await api.getInquiries(activeStatus.value);
  if (currentPage.value > totalPages.value) {
    currentPage.value = totalPages.value;
  }
}

async function onStatusChange() {
  currentPage.value = 1;
  await loadInquiries();
}

async function loadStats() {
  const inqs = await api.getInquiries('All');
  stats.value = {
    total_inquiries: inqs.length,
    new_inquiries: inqs.filter(i => i.status === 'New').length,
    onsite_inquiries: inqs.filter(i => (i.visit_mode || '').toLowerCase() === 'onsite').length,
    online_inquiries: inqs.filter(i => (i.visit_mode || '').toLowerCase() === 'online').length
  };
}

function openInquiry(inq) {
  selectedInquiry.value = inq;
}

async function handleStatusUpdated({ inquiry_id, status, preferred_date }) {
  try {
    await api.updateInquiryStatus(inquiry_id, status, preferred_date);
    if (selectedInquiry.value && selectedInquiry.value.inquiry_id === inquiry_id) {
      selectedInquiry.value.status = status;
      if (preferred_date !== undefined) {
        selectedInquiry.value.preferred_date = preferred_date;
      }
    }
    await loadInquiries();
    await loadStats();
  } catch (e) {
    alert(e.message || 'Failed to update inquiry status.');
  }
}

async function handleNoteAdded({ inquiry_id, comment }) {
  try {
    const res = await api.addInquiryNote(inquiry_id, comment);
    if (selectedInquiry.value && selectedInquiry.value.inquiry_id === inquiry_id && res?.note) {
      if (!selectedInquiry.value.notes) selectedInquiry.value.notes = [];
      selectedInquiry.value.notes.push(res.note);
    }
    await loadInquiries();
  } catch (e) {
    alert(e.message || 'Failed to save inquiry note.');
  }
}
</script>
