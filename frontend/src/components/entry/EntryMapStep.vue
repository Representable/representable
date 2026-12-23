<script setup>
import { computed, onBeforeUnmount, onMounted, ref, shallowRef, watch } from "vue";
import { useI18n } from "vue-i18n";
import { VAlert } from "vuetify/components/VAlert";
import { VBtn } from "vuetify/components/VBtn";
import { VBtnToggle } from "vuetify/components/VBtnToggle";
import { VCard, VCardActions, VCardText, VCardTitle } from "vuetify/components/VCard";
import { VDialog } from "vuetify/components/VDialog";
import { VExpansionPanel, VExpansionPanels } from "vuetify/components/VExpansionPanel";
import { VOverlay } from "vuetify/components/VOverlay";
import { VProgressCircular } from "vuetify/components/VProgressCircular";
import { VSlider } from "vuetify/components/VSlider";
import EntryMapHelpDialog from "./EntryMapHelpDialog.vue";
import { createUnitSelectionMap, unitTypesFor } from "../../map/unit_selection_map.js";
import { MAXIMUM_UNITS, useUnitSelection } from "../../map/use_unit_selection.js";

const WARNING_MILLISECONDS = 7000;

const props = defineProps({
  entryData: { type: Object, required: true },
  answers: { type: Object, required: true },
});
const emit = defineEmits(["saved", "back", "track"]);

const { t } = useI18n();
const { state, drive } = props.entryData;
const unitTypes = unitTypesFor(state.abbreviation);

// the drawing survives a reload of the page
const storageKey = `entry-drawing:${props.entryData.submit_url}`;
const storedDrawing = JSON.parse(sessionStorage.getItem(storageKey) ?? "null");
const unitType = ref(storedDrawing?.unitType ?? (drive?.units ?? "BG"));
const { selection, unitIds, population, tool, isToolbarOpen, radius, warningKey, blockGroupNeighbours, applyClick, undo, reset, clear } =
  useUnitSelection(storedDrawing?.selection ?? {});

const mapContainer = ref(null);
const topSearch = ref(null);
const introSearch = ref(null);
const isReady = ref(false);
const isSaving = ref(false);
const isIntroOpen = ref(!unitIds.value.length);
const isHelpOpen = ref(false);
const isUnitsDialogOpen = ref(false);
const isClearDialogOpen = ref(false);
let unitMap = null;
let warningTimeout;

const otherUnitType = computed(() => (unitType.value === "BG" ? "B" : "BG"));
const answered = computed(() =>
  [
    ["entry.activities", props.answers.comm_activities],
    ["entry.cultural", props.answers.cultural_interests],
    ["entry.economic", props.answers.economic_interests],
    ["entry.needs", props.answers.other_considerations],
    [drive?.custom_question, props.answers.custom_response],
  ]
    .filter(([title, text]) => title && text.trim())
    .map(([title, text]) => ({ title: title.startsWith("entry.") ? t(title) : title, text })),
);

watch([selection, unitType], () => {
  sessionStorage.setItem(storageKey, JSON.stringify({ unitType: unitType.value, selection: selection.value }));
  unitMap?.showSelection(unitIds.value);
});
watch(warningKey, (key) => {
  clearTimeout(warningTimeout);
  if (key) warningTimeout = setTimeout(() => (warningKey.value = ""), WARNING_MILLISECONDS);
});
watch(isHelpOpen, (isOpen) => isOpen && emit("track", "Video Popup"));

// the dialog's content and the map are ready at different times
const introSearchElement = shallowRef(null);
watch([introSearch, introSearchElement], ([container, element]) => container && element && container.append(element));

onMounted(() => {
  // "statesLngLat" is a global from states.js
  const stateCenter = statesLngLat[state.abbreviation.toUpperCase()];
  unitMap = createUnitSelectionMap({
    container: mapContainer.value,
    accessToken: props.entryData.mapbox_key,
    mapboxUserName: props.entryData.mapbox_user_name,
    unitTypes,
    drawLayerName: drive?.draw_layer,
    center: drive?.start_longitude ? [drive.start_longitude, drive.start_latitude] : stateCenter,
    zoom: 6,
    getSelectionRadius: () => radius.value,
    onUnitsClicked: (units) => applyClick(units, unitType.value),
    onReady() {
      unitMap.showSelection(unitIds.value);
      unitMap.showUnitType(unitType.value);
      isReady.value = true;
    },
  });
  topSearch.value.append(unitMap.createPlaceSearch(t("entry.search_location")));
  introSearchElement.value = unitMap.createPlaceSearch(t("entry.search_location"), () => (isIntroOpen.value = false));
  emit("track", "Map Drawing Started");

  // without this the gap check falls back to comparing bounding boxes
  fetch(`/block_group_polygons/${state.abbreviation}/`)
    .then((response) => (response.ok ? response.json() : null))
    .then((neighbours) => (blockGroupNeighbours.value = neighbours));
});

onBeforeUnmount(() => unitMap.remove());

const switchUnits = () => {
  reset();
  unitType.value = otherUnitType.value;
  unitMap.showUnitType(unitType.value);
  isUnitsDialogOpen.value = false;
};

const clearMap = () => {
  clear();
  isClearDialogOpen.value = false;
};
const askToClear = () => {
  if (unitIds.value.length) isClearDialogOpen.value = true;
  else warningKey.value = "nothing_to_clear";
};

const save = async () => {
  const ids = unitIds.value;
  if (!ids.length) return (warningKey.value = "need_drawing");
  if (ids.length > MAXIMUM_UNITS) return (warningKey.value = "too_large");

  isSaving.value = true;
  try {
    const shape = await unitMap.mergedShapeOf(selection.value);
    if (!shape) return (warningKey.value = "map_not_drawn");
    emit("saved", {
      [unitType.value === "BG" ? "block_groups" : "census_blocks"]: ids,
      census_blocks_polygon: shape,
      population: population.value,
    });
  } catch (error) {
    warningKey.value = "map_not_drawn";
    console.error(error);
  } finally {
    isSaving.value = false;
  }
};

defineExpose({ clearStoredDrawing: () => sessionStorage.removeItem(storageKey) });
</script>

<template>
  <section class="map-step">
    <div ref="mapContainer" class="drawing-map"></div>

    <div class="map-top">
      <div ref="topSearch" class="place-search"></div>
      <VAlert v-if="warningKey" type="warning" density="compact" closable class="map-warning" @click:close="warningKey = ''">
        {{ t(`entry.${warningKey}`) }}
      </VAlert>
    </div>

    <div class="map-tools">
      <VBtn :aria-expanded="isToolbarOpen" @click="isToolbarOpen = !isToolbarOpen">{{ t("entry.selection_tool") }}</VBtn>
      <template v-if="isToolbarOpen">
        <div class="tool-panel">
          <VSlider v-model="radius" :min="0" :max="50" :step="1" :thumb-size="12 + radius / 3" :aria-label="t('entry.selection_tool')" hide-details />
          <VBtnToggle v-model="tool" mandatory color="brand" density="compact" variant="outlined">
            <VBtn value="draw">{{ t("entry.draw") }}</VBtn>
            <VBtn value="erase">{{ t("entry.erase") }}</VBtn>
          </VBtnToggle>
          <VBtn variant="text" @click="undo">{{ t("entry.undo") }}</VBtn>
          <VBtn variant="text" @click="askToClear">{{ t("entry.clear_map") }}</VBtn>
        </div>
      </template>
      <VBtn @click="isUnitsDialogOpen = true">
        {{ t(unitType === "BG" ? "entry.use_smaller_units" : "entry.use_larger_units") }}
      </VBtn>
      <p class="population">{{ t("entry.population") }}: {{ population.toLocaleString() }}</p>
    </div>

    <VCard class="community-info" max-width="320">
      <VCardText>
        <h3>{{ answers.entry_name }}</h3>
        <VExpansionPanels variant="accordion" flat class="my-2">
          <VExpansionPanel v-if="answered.length" :title="t('entry.your_community_info')">
            <template #text>
              <template v-for="answer in answered" :key="answer.title">
                <h4>{{ answer.title }}</h4>
                <p class="mb-3">{{ answer.text }}</p>
              </template>
            </template>
          </VExpansionPanel>
        </VExpansionPanels>
        <VBtn variant="text" @click="isHelpOpen = true">{{ t("entry.how_to_draw") }}</VBtn>
      </VCardText>
      <VCardActions class="justify-space-between">
        <VBtn variant="outlined" color="brand" @click="emit('back')">{{ t("entry.edit_info") }}</VBtn>
        <VBtn variant="flat" color="brand" :disabled="!isReady" :loading="isSaving" @click="save">{{ t("entry.save") }}</VBtn>
      </VCardActions>
    </VCard>

    <VOverlay :model-value="isSaving" contained persistent class="align-center justify-center">
      <div class="saving"><VProgressCircular indeterminate color="brand" /> {{ t("entry.saving") }}</div>
    </VOverlay>

    <VDialog v-model="isIntroOpen" max-width="700" class="intro-dialog">
      <VCard>
        <VCardText>
          <p class="mb-3" v-html="t('entry.map_start')"></p>
          <img src="/static/img/gifs/representablegif.gif" alt="" class="intro-image mb-3" />
          <div class="mb-3" v-html="t('entry.map_units_explanation')"></div>
          <div ref="introSearch" class="place-search intro-search"></div>
        </VCardText>
        <VCardActions class="justify-end"><VBtn @click="isIntroOpen = false">{{ t("entry.close") }}</VBtn></VCardActions>
      </VCard>
    </VDialog>

    <EntryMapHelpDialog v-model="isHelpOpen" />

    <VDialog v-model="isUnitsDialogOpen" max-width="520">
      <VCard>
        <VCardTitle>{{ t("entry.change_units") }}</VCardTitle>
        <VCardText>
          <p class="mb-3" v-html="t(unitType === 'BG' ? 'entry.mapping_block_groups' : 'entry.mapping_blocks')"></p>
          <p class="mb-3" v-html="t(unitType === 'BG' ? 'entry.switch_to_blocks_explanation' : 'entry.switch_to_block_groups_explanation')"></p>
          <p class="text-error">{{ t("entry.selection_will_be_erased") }}</p>
        </VCardText>
        <VCardActions class="justify-end">
          <VBtn @click="isUnitsDialogOpen = false">{{ t("entry.switch_units_cancel") }}</VBtn>
          <VBtn color="brand" variant="flat" @click="switchUnits">{{ t(unitType === "BG" ? "entry.switch_to_smaller" : "entry.switch_to_larger") }}</VBtn>
        </VCardActions>
      </VCard>
    </VDialog>

    <VDialog v-model="isClearDialogOpen" max-width="420">
      <VCard>
        <VCardText>{{ t("entry.confirm_clear") }}</VCardText>
        <VCardActions class="justify-end">
          <VBtn @click="isClearDialogOpen = false">{{ t("entry.switch_units_cancel") }}</VBtn>
          <VBtn color="error" variant="flat" @click="clearMap">{{ t("entry.clear_map") }}</VBtn>
        </VCardActions>
      </VCard>
    </VDialog>
  </section>
</template>

<style scoped>
.map-step { position: relative; height: calc(100vh - 140px); min-height: 560px; }
/* MapLibre sets position on its container, so it is sized rather than positioned */
.drawing-map { width: 100%; height: 100%; }
.map-top { position: absolute; top: 12px; left: 50%; transform: translateX(-50%); width: min(480px, calc(100% - 120px)); }
.map-warning { margin-top: 8px; }
.map-tools { position: absolute; bottom: 40px; left: 12px; display: flex; flex-direction: column; align-items: flex-start; gap: 8px; }
.tool-panel { display: flex; flex-direction: column; gap: 8px; width: 220px; padding: 12px; border-radius: 8px; background: #fff; }
.population { padding: 4px 12px; border-radius: 999px; background: #fff; }
.community-info { position: absolute; bottom: 40px; right: 12px; max-height: 60%; overflow: auto; }
.saving { display: flex; gap: 12px; align-items: center; padding: 16px 24px; border-radius: 8px; background: #fff; }
.intro-image { display: block; max-width: 220px; margin: 0 auto; }
.place-search :deep(.mapboxgl-ctrl-geocoder) { width: 100%; max-width: none; margin: 0; }
.intro-search { min-height: 44px; }
@media (max-width: 760px) {
  .map-step { height: auto; }
  .drawing-map { height: 65vh; }
  .map-top { width: calc(100% - 24px); }
  .map-tools { position: static; padding: 12px; }
  .community-info { position: static; max-width: none !important; max-height: none; margin: 0 12px 12px; }
}
</style>

<!-- the dialog is drawn outside this component, so these cannot be scoped -->
<style>
/* address suggestions hang below the card, so the whole overlay scrolls instead of the card */
.intro-dialog.v-overlay { overflow-y: auto; }
.intro-dialog > .v-overlay__scrim { position: fixed; }
/* in the flow, so that auto margins centre it without cutting off the top; no containment,
   so that suggestions reaching past the screen can be scrolled to */
.intro-dialog > .v-overlay__content { position: relative; max-height: none; margin: auto; contain: none; }
.intro-dialog > .v-overlay__content > .v-card,
.intro-dialog .v-card-text { overflow: visible; }
</style>
