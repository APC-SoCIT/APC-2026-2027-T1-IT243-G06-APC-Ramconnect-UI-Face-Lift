<template>
  <div class="flex flex-col md:flex-row min-h-screen bg-slate-100">
    <StaffSidebar :active-tab="activeTab" @select="activeTab = $event" />

    <component :is="activeComponent" @navigate="activeTab = $event" />
  </div>
</template>

<script setup>
import { ref, computed } from 'vue';
import StaffSidebar from '../../components/staff/StaffSidebar.vue';
import StaffDashboardPanel from '../../components/staff/StaffDashboardPanel.vue';
import InquiriesPanel from '../../components/staff/InquiriesPanel.vue';
import ApplicantsPanel from '../../components/staff/ApplicantsPanel.vue';
import FormBuilderPanel from '../../components/staff/FormBuilderPanel.vue';
import ProgramsPanel from '../../components/staff/ProgramsPanel.vue';
import FrontPageSettingsPanel from '../../components/staff/FrontPageSettingsPanel.vue';

const activeTab = ref('inquiries');

const panels = {
  dashboard: StaffDashboardPanel,
  inquiries: InquiriesPanel,
  applicants: ApplicantsPanel,
  'form-builder': FormBuilderPanel,
  programs: ProgramsPanel,
  design: FrontPageSettingsPanel
};

const activeComponent = computed(() => panels[activeTab.value] || InquiriesPanel);
</script>
