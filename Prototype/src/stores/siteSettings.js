import { defineStore } from 'pinia';
import { ref } from 'vue';
import { api } from '../api/client';

export const useSiteSettingsStore = defineStore('siteSettings', () => {
  const settings = ref({});
  const courses = ref([]);
  const milestones = ref([]);
  const promos = ref([]);
  const formSections = ref([]);
  const isLoading = ref(true);

  function applyThemeColors(s) {
    if (typeof document === 'undefined' || !s) return;
    const root = document.documentElement.style;
    if (s.gold_color) root.setProperty('--apc-gold', s.gold_color);
    if (s.navy_color) root.setProperty('--apc-navy', s.navy_color);
  }

  async function fetchAll() {
    isLoading.value = true;
    try {
      const [s, c, m, p, f] = await Promise.all([
        api.getSettings(),
        api.getCourses(),
        api.getMilestones(),
        api.getPromos(),
        api.getFormSchema()
      ]);
      settings.value = s;
      applyThemeColors(s);
      courses.value = c;
      milestones.value = m;
      promos.value = p;
      formSections.value = f;
    } catch (e) {
      console.error("Error loading site settings", e);
    } finally {
      isLoading.value = false;
    }
  }

  async function updateSettings(newSettings) {
    const merged = { ...settings.value, ...newSettings };
    const res = await api.saveSiteSettings(merged);
    settings.value = res.settings || merged;
    applyThemeColors(settings.value);
    return settings.value;
  }

  async function updateFormSections(newSections) {
    const res = await api.saveFormSections(newSections);
    formSections.value = res.sections || newSections;
    return formSections.value;
  }

  return {
    settings,
    courses,
    milestones,
    promos,
    formSections,
    isLoading,
    fetchAll,
    updateSettings,
    updateFormSections
  };
});
