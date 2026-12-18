<template>
  <div class="fixed inset-0 z-50 overflow-hidden bg-slate-900/40 backdrop-blur-sm flex justify-end animate-fade-in">
    <div class="w-full max-w-2xl bg-white shadow-2xl flex flex-col h-full transform transition-transform">
      <!-- Drawer Header -->
      <div class="p-6 border-b border-slate-200 bg-slate-50 flex items-center justify-between">
        <div>
          <div class="flex items-center space-x-2">
            <span class="text-xs font-mono font-bold bg-apc-navy text-white px-2 py-0.5 rounded">
              {{ applicant.appform_id }}
            </span>
            <StatusBadge :status="applicant.status" />
          </div>
          <h3 class="mt-2 text-xl font-bold text-slate-900">
            {{ applicant.first_name }} {{ applicant.middle_name ? applicant.middle_name + ' ' : '' }}{{ applicant.last_name }}
          </h3>
          <p class="text-xs text-apc-navy font-semibold">{{ applicant.course_name }} ({{ applicant.course_id }})</p>
        </div>
        <button @click="$emit('close')" class="text-slate-400 hover:text-slate-600 p-2 rounded-full hover:bg-slate-200">
          <X class="w-5 h-5" />
        </button>
      </div>

      <!-- Drawer Body -->
      <div class="flex-1 overflow-y-auto p-6 space-y-6">
        <!-- Status & Evaluation Action Box -->
        <div class="p-5 rounded-2xl bg-slate-50 border border-slate-300">
          <h4 class="text-xs font-bold uppercase tracking-wider text-slate-700 mb-3 flex items-center space-x-1.5">
            <CheckCircle class="w-4 h-4 text-emerald-600" />
            <span>Admissions Officer Evaluation Controls</span>
          </h4>

          <div class="grid grid-cols-2 sm:grid-cols-4 gap-2 mb-4">
            <button
              @click="setStatus('Qualified')"
              :class="targetStatus === 'Qualified' ? 'ring-2 ring-emerald-500 bg-emerald-600 text-white' : 'bg-emerald-50 text-emerald-800 hover:bg-emerald-100'"
              class="py-2.5 px-3 rounded-lg text-xs font-bold border border-emerald-300 transition-all text-center"
            >
              Qualify
            </button>
            <button
              @click="setStatus('Incomplete Dossier')"
              :class="targetStatus === 'Incomplete Dossier' ? 'ring-2 ring-orange-500 bg-orange-600 text-white' : 'bg-orange-50 text-orange-800 hover:bg-orange-100'"
              class="py-2.5 px-3 rounded-lg text-xs font-bold border border-orange-300 transition-all text-center"
            >
              Incomplete
            </button>
            <button
              @click="setStatus('Under Review')"
              :class="targetStatus === 'Under Review' ? 'ring-2 ring-blue-500 bg-blue-600 text-white' : 'bg-blue-50 text-blue-800 hover:bg-blue-100'"
              class="py-2.5 px-3 rounded-lg text-xs font-bold border border-blue-300 transition-all text-center"
            >
              Under Review
            </button>
            <button
              @click="setStatus('Rejected')"
              :class="targetStatus === 'Rejected' ? 'ring-2 ring-rose-500 bg-rose-600 text-white' : 'bg-rose-50 text-rose-800 hover:bg-rose-100'"
              class="py-2.5 px-3 rounded-lg text-xs font-bold border border-rose-300 transition-all text-center"
            >
              Reject
            </button>
          </div>

          <div>
            <label class="block text-xs font-bold text-slate-700 mb-1">
              Officer Remarks / Required Resubmissions (Rendered on Applicant's Portal):
            </label>
            <textarea
              v-model="notes"
              rows="3"
              placeholder="e.g. Please re-upload legible copy of Form 137 or PSA Birth Certificate..."
              class="w-full text-xs bg-white border border-slate-300 rounded-lg p-3 text-slate-900 focus:ring-2 focus:ring-apc-gold outline-none"
            ></textarea>
          </div>

          <div class="mt-3 flex justify-end">
            <button
              @click="saveEvaluation"
              class="bg-apc-navy hover:bg-apc-navyLight text-white font-bold text-xs px-5 py-2.5 rounded-lg transition-colors shadow-sm"
            >
              Save Dossier Evaluation
            </button>
          </div>
        </div>

        <!-- Student ID & Official Record if Enrolled -->
        <div v-if="applicant.status === 'Enrolled'" class="p-4 rounded-xl bg-amber-50 border border-amber-300">
          <div class="flex items-center space-x-2 text-amber-900 font-bold text-xs">
            <Award class="w-4 h-4 text-apc-goldDark" />
            <span>Official Institutional Student Record</span>
          </div>
          <div class="mt-2 grid grid-cols-2 gap-3 text-xs">
            <div>
              <span class="text-slate-500 text-[11px] block">Allocated Student ID:</span>
              <span class="font-mono font-bold text-slate-900">{{ applicant.student_id || '2026-10492' }}</span>
            </div>
            <div>
              <span class="text-slate-500 text-[11px] block">M365 Student Email:</span>
              <span class="font-mono font-bold text-slate-900">{{ applicant.student_email }}</span>
            </div>
          </div>
        </div>

        <!-- Applicant Profile Details (View or Edit Mode) -->
        <div>
          <div class="flex items-center justify-between mb-3">
            <h4 class="text-xs font-bold text-slate-500 uppercase tracking-wider">Applicant Application Details</h4>
            <button
              type="button"
              @click="isEditing = !isEditing"
              class="text-xs font-bold px-3 py-1 rounded-lg border border-slate-300 bg-white hover:bg-slate-50 text-apc-navy transition-colors"
            >
              {{ isEditing ? 'Cancel Edit' : 'Edit Application Form' }}
            </button>
          </div>

          <!-- Edit Mode Form -->
          <div v-if="isEditing" class="p-4 bg-amber-50/50 rounded-2xl border border-amber-200 space-y-4 text-xs">
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div class="sm:col-span-2">
                <label class="block text-[11px] font-bold text-slate-700 mb-1">Target Program</label>
                <select v-model="editForm.course_id" class="w-full bg-white border border-slate-300 rounded-lg px-2.5 py-2 text-slate-900">
                  <option v-for="c in siteStore.courses" :key="c.id" :value="c.id">{{ c.id }} — {{ c.name }}</option>
                </select>
              </div>
              <div>
                <label class="block text-[11px] font-bold text-slate-700 mb-1">First Name</label>
                <input v-model="editForm.first_name" type="text" class="w-full bg-white border border-slate-300 rounded-lg px-2.5 py-1.5 text-slate-900" />
              </div>
              <div>
                <label class="block text-[11px] font-bold text-slate-700 mb-1">Middle Name</label>
                <input v-model="editForm.middle_name" type="text" class="w-full bg-white border border-slate-300 rounded-lg px-2.5 py-1.5 text-slate-900" />
              </div>
              <div>
                <label class="block text-[11px] font-bold text-slate-700 mb-1">Last Name</label>
                <input v-model="editForm.last_name" type="text" class="w-full bg-white border border-slate-300 rounded-lg px-2.5 py-1.5 text-slate-900" />
              </div>
              <div>
                <label class="block text-[11px] font-bold text-slate-700 mb-1">Mobile Number</label>
                <input v-model="editForm.mobile" type="text" class="w-full bg-white border border-slate-300 rounded-lg px-2.5 py-1.5 text-slate-900" />
              </div>
              <div>
                <label class="block text-[11px] font-bold text-slate-700 mb-1">Date of Birth</label>
                <input v-model="editForm.birth_date" type="date" class="w-full bg-white border border-slate-300 rounded-lg px-2.5 py-1.5 text-slate-900" />
              </div>
              <div>
                <label class="block text-[11px] font-bold text-slate-700 mb-1">Entry Status</label>
                <select v-model="editForm.entry_status" class="w-full bg-white border border-slate-300 rounded-lg px-2.5 py-1.5 text-slate-900">
                  <option value="Freshman">Freshman</option>
                  <option value="Transferee">Transferee</option>
                  <option value="Second Degree">Second Degree</option>
                </select>
              </div>
              <div>
                <label class="block text-[11px] font-bold text-slate-700 mb-1">Sex</label>
                <select v-model="editForm.sex" class="w-full bg-white border border-slate-300 rounded-lg px-2.5 py-1.5 text-slate-900">
                  <option value="Male">Male</option>
                  <option value="Female">Female</option>
                  <option value="Prefer not to say">Prefer not to say</option>
                </select>
              </div>
              <div>
                <label class="block text-[11px] font-bold text-slate-700 mb-1">Nationality</label>
                <input v-model="editForm.nationality" type="text" class="w-full bg-white border border-slate-300 rounded-lg px-2.5 py-1.5 text-slate-900" />
              </div>
              <div>
                <label class="block text-[11px] font-bold text-slate-700 mb-1">Academic Year</label>
                <input v-model="editForm.acad_year" type="text" class="w-full bg-white border border-slate-300 rounded-lg px-2.5 py-1.5 text-slate-900" />
              </div>
              <div>
                <label class="block text-[11px] font-bold text-slate-700 mb-1">Term</label>
                <input v-model="editForm.term" type="text" class="w-full bg-white border border-slate-300 rounded-lg px-2.5 py-1.5 text-slate-900" />
              </div>
              <div class="sm:col-span-2">
                <label class="block text-[11px] font-bold text-slate-700 mb-1">Home Address</label>
                <input v-model="editForm.home_address" type="text" class="w-full bg-white border border-slate-300 rounded-lg px-2.5 py-1.5 text-slate-900" />
              </div>
              <div>
                <label class="block text-[11px] font-bold text-slate-700 mb-1">City / Municipality</label>
                <input v-model="editForm.city" type="text" class="w-full bg-white border border-slate-300 rounded-lg px-2.5 py-1.5 text-slate-900" />
              </div>
              <div>
                <label class="block text-[11px] font-bold text-slate-700 mb-1">Previous School</label>
                <input v-model="editForm.prev_school" type="text" class="w-full bg-white border border-slate-300 rounded-lg px-2.5 py-1.5 text-slate-900" />
              </div>
              <div>
                <label class="block text-[11px] font-bold text-slate-700 mb-1">School Sector</label>
                <select v-model="editForm.prev_school_sector" class="w-full bg-white border border-slate-300 rounded-lg px-2.5 py-1.5 text-slate-900">
                  <option value="Private">Private</option>
                  <option value="Public">Public</option>
                </select>
              </div>
              <div>
                <label class="block text-[11px] font-bold text-slate-700 mb-1">Last Year Attended</label>
                <input v-model="editForm.prev_school_year" type="text" class="w-full bg-white border border-slate-300 rounded-lg px-2.5 py-1.5 text-slate-900" />
              </div>
            </div>

            <div class="flex justify-end pt-2">
              <button
                type="button"
                @click="saveApplicationEdit"
                class="bg-apc-gold hover:bg-apc-goldDark text-apc-navy font-bold text-xs px-5 py-2.5 rounded-lg shadow-sm"
              >
                Save Application Changes
              </button>
            </div>
          </div>

          <!-- Read-only View Mode -->
          <div v-else class="grid grid-cols-2 sm:grid-cols-3 gap-3 text-xs">
            <div class="p-3 bg-slate-50 rounded-lg border border-slate-200">
              <span class="text-slate-400 block text-[11px]">Email Address</span>
              <span class="font-semibold text-slate-800 break-all">{{ applicant.email }}</span>
            </div>
            <div class="p-3 bg-slate-50 rounded-lg border border-slate-200">
              <span class="text-slate-400 block text-[11px]">Mobile Phone</span>
              <span class="font-semibold text-slate-800">{{ applicant.mobile }}</span>
            </div>
            <div class="p-3 bg-slate-50 rounded-lg border border-slate-200">
              <span class="text-slate-400 block text-[11px]">Date of Birth</span>
              <span class="font-semibold text-slate-800">{{ applicant.birth_date || 'N/A' }}</span>
            </div>
            <div class="p-3 bg-slate-50 rounded-lg border border-slate-200">
              <span class="text-slate-400 block text-[11px]">Sex / Nationality</span>
              <span class="font-semibold text-slate-800">{{ applicant.sex || 'N/A' }} / {{ applicant.nationality || 'Filipino' }}</span>
            </div>
            <div class="p-3 bg-slate-50 rounded-lg border border-slate-200">
              <span class="text-slate-400 block text-[11px]">Entry Status</span>
              <span class="font-semibold text-slate-800">{{ applicant.entry_status || 'Freshman' }}</span>
            </div>
            <div class="p-3 bg-slate-50 rounded-lg border border-slate-200">
              <span class="text-slate-400 block text-[11px]">Intake Term</span>
              <span class="font-semibold text-slate-800">{{ applicant.acad_year }}, {{ applicant.term }}</span>
            </div>
            <div class="col-span-2 sm:col-span-3 p-3 bg-slate-50 rounded-lg border border-slate-200">
              <span class="text-slate-400 block text-[11px]">Residential Address</span>
              <span class="font-semibold text-slate-800">{{ applicant.home_address }}, {{ applicant.city }}</span>
            </div>
          </div>
        </div>

        <!-- Academic Background -->
        <div>
          <h4 class="text-xs font-bold text-slate-500 uppercase tracking-wider mb-3">Academic Background</h4>
          <div class="grid grid-cols-3 gap-3 text-xs">
            <div class="col-span-2 p-3 bg-slate-50 rounded-lg border border-slate-200">
              <span class="text-slate-400 block text-[11px]">Previous School</span>
              <span class="font-semibold text-slate-800">{{ applicant.prev_school || 'N/A' }}</span>
            </div>
            <div class="p-3 bg-slate-50 rounded-lg border border-slate-200">
              <span class="text-slate-400 block text-[11px]">Sector / Year</span>
              <span class="font-semibold text-slate-800">{{ applicant.prev_school_sector }} ({{ applicant.prev_school_year }})</span>
            </div>
          </div>
        </div>

        <!-- Dynamic Form Builder Answers -->
        <div v-if="applicant.answers && Object.keys(applicant.answers).length">
          <h4 class="text-xs font-bold text-slate-500 uppercase tracking-wider mb-3">Additional Form Questionnaire Responses</h4>
          <div class="bg-slate-50 rounded-xl p-4 border border-slate-200 space-y-2 text-xs">
            <div v-for="(val, key) in applicant.answers" :key="key" class="flex justify-between py-1 border-b border-slate-200 last:border-0">
              <span class="font-medium text-slate-500 capitalize">{{ key.replace(/_/g, ' ') }}:</span>
              <span class="font-bold text-slate-800">{{ val }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, watch } from 'vue';
import StatusBadge from '../common/StatusBadge.vue';
import { useSiteSettingsStore } from '../../stores/siteSettings';
import { X, CheckCircle, Award } from 'lucide-vue-next';

const props = defineProps({
  applicant: {
    type: Object,
    required: true
  }
});

const emit = defineEmits(['close', 'status-updated', 'application-updated']);
const siteStore = useSiteSettingsStore();

const targetStatus = ref(props.applicant.status);
const notes = ref(props.applicant.officer_notes || '');
const isEditing = ref(false);
const editForm = reactive({});

function syncFromApplicant(val) {
  if (!val) return;
  targetStatus.value = val.status;
  notes.value = val.officer_notes || '';
  Object.assign(editForm, {
    course_id: val.course_id || '',
    first_name: val.first_name || '',
    middle_name: val.middle_name || '',
    last_name: val.last_name || '',
    mobile: val.mobile || '',
    birth_date: val.birth_date || '',
    sex: val.sex || 'Male',
    nationality: val.nationality || 'Filipino',
    entry_status: val.entry_status || 'Freshman',
    acad_year: val.acad_year || '2026-2027',
    term: val.term || 'Term 1',
    home_address: val.home_address || '',
    city: val.city || '',
    prev_school: val.prev_school || '',
    prev_school_sector: val.prev_school_sector || 'Private',
    prev_school_year: val.prev_school_year || ''
  });
}

syncFromApplicant(props.applicant);
watch(() => props.applicant, (val) => {
  isEditing.value = false;
  syncFromApplicant(val);
});

function setStatus(st) {
  targetStatus.value = st;
}

function saveEvaluation() {
  emit('status-updated', {
    appform_id: props.applicant.appform_id,
    status: targetStatus.value,
    officer_notes: notes.value
  });
}

function saveApplicationEdit() {
  emit('application-updated', {
    appform_id: props.applicant.appform_id,
    payload: { ...editForm }
  });
  isEditing.value = false;
}
</script>
