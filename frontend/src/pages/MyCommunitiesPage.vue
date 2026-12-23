<script setup>
/* The signed-in visitor's own communities, with a delete button for each. */
import { onMounted, onUnmounted, reactive, ref } from "vue";
import { useI18n } from "vue-i18n";
import { ApiError, requestJson } from "../api_client.js";
import {
  addStandardMapControls,
  boundsOfGeometry,
  COMMUNITY_FILL_COLOR,
  COMMUNITY_OUTLINE_COLOR,
  createMapboxStyledMap,
  LIGHT_BASEMAP_URL,
} from "../map/create_map.js";
import { VCard, VCardText } from "vuetify/components/VCard";
import { VCheckboxBtn } from "vuetify/components/VCheckbox";
import { VChip } from "vuetify/components/VChip";
import { VCol, VRow } from "vuetify/components/VGrid";
import AppShell from "../components/layout/AppShell.vue";
import ConfirmButton from "../components/shared/ConfirmButton.vue";
import CommunityTestimony from "../components/info/CommunityTestimony.vue";
import { showToast } from "../composables/toast.js";

const props = defineProps({ pageData: { type: Object, required: true } });
const { t } = useI18n();
const communities = ref(props.pageData.communities);

const mapContainer = ref(null);
let map = null;
const hiddenEntryIds = reactive(new Set());
const hoveredEntryId = ref(null);

const fillLayerId = (entryId) => `community-${entryId}`;
const outlineLayerId = (entryId) => `community-${entryId}-outline`;

/** Applies the checkbox and hover state; hovering reveals a hidden community temporarily. */
function redrawCommunity(community) {
  const { entry_id: entryId } = community;
  if (!map.getLayer(fillLayerId(entryId))) return;
  const isHovered = hoveredEntryId.value === entryId;
  const visibility = isHovered || !hiddenEntryIds.has(entryId) ? "visible" : "none";
  map.setLayoutProperty(fillLayerId(entryId), "visibility", visibility);
  map.setLayoutProperty(outlineLayerId(entryId), "visibility", visibility);
  map.setPaintProperty(fillLayerId(entryId), "fill-opacity", isHovered ? 0.45 : 0.2);
  map.setPaintProperty(outlineLayerId(entryId), "line-width", isHovered ? 4 : 2);
}

function setHovered(community, isHovered) {
  hoveredEntryId.value = isHovered ? community.entry_id : null;
  redrawCommunity(community);
}

function setShown(community, isShown) {
  if (isShown) hiddenEntryIds.delete(community.entry_id);
  else hiddenEntryIds.add(community.entry_id);
  redrawCommunity(community);
}

function removeFromMap({ entry_id: entryId }) {
  if (!map?.getSource(fillLayerId(entryId))) return;
  map.removeLayer(fillLayerId(entryId));
  map.removeLayer(outlineLayerId(entryId));
  map.removeSource(fillLayerId(entryId));
}

async function deleteCommunity(community) {
  let toast = [t("toast.community_deleted")];
  try {
    await requestJson(`/api/my-communities/${community.entry_id}/`, { method: "DELETE" });
  } catch (error) {
    if (!(error instanceof ApiError && error.status === 404)) throw error;
    toast = [t("already_deleted"), "warning"];
  }
  removeFromMap(community);
  communities.value = communities.value.filter((other) => other !== community);
  showToast(...toast);
}

function zoomToCommunity(community) {
  map.fitBounds(boundsOfGeometry(community.geometry), { padding: 100 });
}

onMounted(() => {
  if (!communities.value.length) return;
  map = createMapboxStyledMap({
    container: mapContainer.value,
    mapboxStyleUrl: LIGHT_BASEMAP_URL,
    accessToken: props.pageData.mapbox_access_token,
  });
  addStandardMapControls(map, props.pageData.mapbox_access_token);
  map.on("load", () => {
    for (const community of communities.value) {
      const sourceId = fillLayerId(community.entry_id);
      map.addSource(sourceId, { type: "geojson", data: { type: "Feature", geometry: community.geometry, properties: {} } });
      map.addLayer({ id: sourceId, type: "fill", source: sourceId, paint: { "fill-color": COMMUNITY_FILL_COLOR, "fill-opacity": 0.2 } });
      map.addLayer({ id: outlineLayerId(community.entry_id), type: "line", source: sourceId, paint: { "line-color": COMMUNITY_OUTLINE_COLOR, "line-width": 2 } });
    }
    zoomToCommunity(communities.value[0]);
  });
});
onUnmounted(() => map?.remove());
</script>

<template>
  <AppShell>
    <VRow class="ma-0 ga-0">
      <VCol cols="12" md="6" class="community-list pa-4">
        <template v-if="communities.length">
          <h2 class="text-title-large mb-3">{{ t("community_information") }}</h2>
          <VCard
            v-for="community in communities"
            :key="community.entry_id"
            variant="outlined"
            class="mb-3"
            @mouseenter="setHovered(community, true)"
            @mouseleave="setHovered(community, false)"
            @click="zoomToCommunity(community)"
          >
            <VCardText>
              <div class="d-flex align-start ga-3">
                <div class="flex-grow-1 community-summary">
                  <a class="text-uppercase" :href="community.submission_url">{{ community.name }}</a>
                  <div class="mt-1">
                    <VChip v-if="community.organization_name" color="brand" size="small" class="mr-1">{{ community.organization_name }}</VChip>
                    <VChip v-if="community.drive_name" size="small">{{ community.drive_name }}</VChip>
                  </div>
                  <CommunityTestimony :community="community" />
                </div>
                <label class="d-flex flex-column align-center" @click.stop>
                  <span class="text-caption">{{ t("show") }}</span>
                  <VCheckboxBtn :model-value="!hiddenEntryIds.has(community.entry_id)" color="brand" :aria-label="t('show')" @update:model-value="setShown(community, $event)" />
                </label>
                <div @click.stop>
                  <ConfirmButton
                    :label="t('delete')"
                    :question="t('delete_community_question')"
                    :explanation="t('delete_community_explanation', { name: community.name })"
                    :confirm-label="t('delete_community_confirm')"
                    @confirm="deleteCommunity(community)"
                  />
                </div>
              </div>
            </VCardText>
          </VCard>
        </template>
        <VCard v-else flat color="background">
          <VCardText>
            <h3 class="text-headline-small mb-3">{{ t("no_entries") }}</h3>
            <a href="/state_selection">{{ t("add_your_community") }}</a>
          </VCardText>
        </VCard>
      </VCol>
      <VCol cols="12" md="6" class="pa-0 side-map">
        <div id="map" ref="mapContainer" class="map-visualization"></div>
      </VCol>
    </VRow>
  </AppShell>
</template>

<style>
.community-list {
  max-height: calc(100vh - 86px);
  overflow-y: auto;
}

.community-summary {
  min-width: 0;
  overflow-wrap: anywhere;
}

.side-map {
  height: calc(100vh - 86px);
  min-height: 300px;
}
</style>
