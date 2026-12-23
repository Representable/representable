<script setup>
/*
 * How redistricting works somewhere: a drive organizer's own wording if they
 * wrote some, otherwise the state's.
 */
import { computed } from "vue";
import { useI18n } from "vue-i18n";
import { VExpansionPanel, VExpansionPanelText, VExpansionPanelTitle, VExpansionPanels } from "vuetify/components/VExpansionPanel";
import { VCol, VContainer, VRow } from "vuetify/components/VGrid";
import mapInformationImage from "../../../../main/static/img/map-info.svg";

const props = defineProps({
  stateInfo: { type: Object, default: null },
  customInfo: { type: Object, default: null },
  organization: { type: Object, default: null },
});
const { t } = useI18n();

const state = props.stateInfo;
const custom = props.customInfo;
const logoUrl = props.organization?.logo_url;

/* "html" is only ever the state's rich text, which staff write; organizers' text stays plain. */
const sections = computed(() => {
  if (custom) {
    return [
      { title: custom.redistricting_title, text: custom.redistricting_text },
      { title: custom.criteria_title, text: custom.criteria_text },
      { title: `${t("drive_page.communities_of_interest_in")} ${state?.name ?? ""}`, text: custom.communities_of_interest_text },
    ];
  }
  if (!state) return [];
  return [
    { title: `${t("drive_page.how_redistricting_works")} ${state.name}?`, html: state.content_news },
    { title: `${state.name}'s ${t("drive_page.redistricting_criteria")}`, html: state.content_criteria },
    { title: `${t("drive_page.communities_of_interest_in")} ${state.name}`, html: state.content_coi },
  ];
});

const trackStateMapClick = () => window.mixpanel?.track("Clicked through to state map from state page");
const trackOrganizationClick = () => window.mixpanel?.track("Clicked through to org map from state page");
</script>

<template>
  <VContainer v-if="sections.length" id="state-info" class="pb-12">
    <VRow>
      <VCol cols="12" md="4" class="text-center">
        <template v-if="logoUrl">
          <img class="w-50 pa-5" :src="logoUrl" :alt="organization.name" />
          <h3>
            <a :href="organization.page_url" @click="trackOrganizationClick">
              {{ t("drive_page.organized_by") }} {{ organization.name }} <i class="fas fa-arrow-circle-right"></i>
            </a>
          </h3>
        </template>
        <div v-else class="d-none d-md-block">
          <img class="w-100" :src="mapInformationImage" alt="image of map with information icon" />
          <h3 v-if="state">
            <a :href="state.map_url" target="_blank" @click="trackStateMapClick">
              {{ t("drive_page.see_state_maps") }} {{ state.name }} <i class="fas fa-arrow-circle-right"></i>
            </a>
          </h3>
        </div>
      </VCol>

      <VCol cols="12" md="8">
        <VExpansionPanels flat multiple class="ga-6">
          <VExpansionPanel v-for="section in sections" :key="section.title" rounded="lg">
            <VExpansionPanelTitle>
              <h5 class="dark-gray-text font-weight-bold ma-0">{{ section.title }}</h5>
            </VExpansionPanelTitle>
            <VExpansionPanelText>
              <div v-if="section.html !== undefined" v-html="section.html"></div>
              <div v-else class="user-text">{{ section.text }}</div>
            </VExpansionPanelText>
          </VExpansionPanel>
        </VExpansionPanels>
        <h5 v-if="state" class="d-md-none text-center mt-6">
          <a :href="state.map_url" target="_blank" @click="trackStateMapClick">
            {{ t("drive_page.see_state_maps") }} {{ state.name }} <i class="fas fa-arrow-circle-right"></i>
          </a>
        </h5>
      </VCol>
    </VRow>
  </VContainer>
</template>
