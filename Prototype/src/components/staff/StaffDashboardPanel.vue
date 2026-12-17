<template>
  <div class="flex-1 flex flex-col min-w-0">
    <header class="bg-white border-b border-slate-200 px-4 sm:px-8 py-4 sm:py-5">
      <h1 class="text-lg sm:text-2xl font-extrabold text-slate-900 tracking-tight">Admissions Dashboard</h1>
    </header>

    <main class="flex-1 p-4 sm:p-6 lg:p-8 space-y-6 overflow-y-auto">
      <div class="grid grid-cols-1 sm:grid-cols-3 gap-3 sm:gap-5">
        <div class="bg-white p-4 sm:p-5 rounded-2xl border border-amber-200 shadow-sm">
          <span class="text-[11px] text-amber-800 font-bold uppercase tracking-wider block">New / Unhandled</span>
          <span class="text-2xl sm:text-3xl font-black text-amber-900 mt-1 block">{{ stats.new_inquiries }}</span>
        </div>
        <div class="bg-white p-4 sm:p-5 rounded-2xl border border-slate-200 shadow-sm">
          <span class="text-[11px] text-slate-500 font-bold uppercase tracking-wider block">New Inquiries (Last 7 Days)</span>
          <span class="text-2xl sm:text-3xl font-black text-slate-900 mt-1 block">{{ stats.weekly_inquiries }}</span>
        </div>
        <div class="bg-white p-4 sm:p-5 rounded-2xl border border-slate-200 shadow-sm">
          <span class="text-[11px] text-slate-500 font-bold uppercase tracking-wider block">New Applications (Last 7 Days)</span>
          <span class="text-2xl sm:text-3xl font-black text-slate-900 mt-1 block">{{ stats.weekly_applications }}</span>
        </div>
      </div>

      <!-- Compact Latest Inquiries Preview -->
      <section class="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden max-w-2xl">
        <div class="px-4 py-2.5 border-b border-slate-100">
          <h2 class="text-xs font-bold uppercase tracking-wider text-slate-500">Latest Inquiries</h2>
        </div>

        <div v-if="latestInquiries.length" class="divide-y divide-slate-100">
          <div
            v-for="inq in latestInquiries"
            :key="inq.inquiry_id"
            class="px-4 py-2.5 space-y-1"
          >
            <div class="flex flex-wrap items-center justify-between gap-2">
              <div class="flex items-center space-x-2 min-w-0">
                <span class="font-mono text-[10px] font-semibold text-apc-navy bg-slate-100 px-1.5 py-0.5 rounded">
                  {{ inq.inquiry_id }}
                </span>
                <span class="text-xs font-semibold text-slate-800 truncate">
                  {{ inq.first_name }} {{ inq.last_name }}
                </span>
              </div>
              <StatusBadge :status="inq.status" />
            </div>
            <p class="text-[11px] text-slate-500 leading-snug line-clamp-1">
              {{ inq.question || 'No message provided.' }}
            </p>
          </div>
        </div>

        <div v-else class="p-4 text-center text-xs text-slate-400">
          No inquiries recorded yet.
        </div>
      </section>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { api } from '../../api/client';
import StatusBadge from '../common/StatusBadge.vue';

const stats = ref({
  new_inquiries: 0,
  weekly_inquiries: 0,
  weekly_applications: 0
});

const latestInquiries = ref([]);

function isWithinLastWeek(dateStr) {
  if (!dateStr) return false;
  const ts = Date.parse(dateStr);
  if (Number.isNaN(ts)) return false;
  const sevenDaysAgo = Date.now() - 7 * 24 * 60 * 60 * 1000;
  return ts >= sevenDaysAgo;
}

onMounted(async () => {
  const [inqs, apps] = await Promise.all([api.getInquiries('All'), api.getApplicants()]);
  stats.value = {
    new_inquiries: inqs.filter(i => i.status === 'New').length,
    weekly_inquiries: inqs.filter(i => isWithinLastWeek(i.created_at)).length,
    weekly_applications: apps.filter(a => isWithinLastWeek(a.created_at)).length
  };
  latestInquiries.value = inqs.slice(0, 2);
});
</script>
