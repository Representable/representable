<script setup>
import { csrfToken } from "../api_client.js";
/* The state map and the organization / drive map: a searchable list beside every community's outline. */
import { computed, onMounted, onUnmounted, reactive, ref } from "vue";
import { useI18n } from "vue-i18n";
import {
  addStandardMapControls,
  boundsOfGeometry,
  COMMUNITY_FILL_COLOR,
  COMMUNITY_OUTLINE_COLOR,
  createMapboxStyledMap,
  findFirstLabelLayerId,
  LIGHT_BASEMAP_URL,
  maplibregl,
} from "../map/create_map.js";
import { useReferenceLayers } from "../map/use_reference_layers.js";
import { VBtn } from "vuetify/components/VBtn";
import { VCard, VCardActions, VCardText } from "vuetify/components/VCard";
import { VCheckboxBtn } from "vuetify/components/VCheckbox";
import { VChip } from "vuetify/components/VChip";
import { VDialog } from "vuetify/components/VDialog";
import { VExpansionPanel, VExpansionPanelText, VExpansionPanelTitle, VExpansionPanels } from "vuetify/components/VExpansionPanel";
import { VFileInput } from "vuetify/components/VFileInput";
import { VCol, VRow } from "vuetify/components/VGrid";
import { VTextField } from "vuetify/components/VTextField";
import AppShell from "../components/layout/AppShell.vue";
import LayerSwitches from "../components/map/LayerSwitches.vue";
import CommunityTestimony from "../components/info/CommunityTestimony.vue";
import MapLegend from "../components/map/MapLegend.vue";

const props = defineProps({ pageData: { type: Object, required: true } });
const { t } = useI18n();
const { communities, state_abbreviation: stateAbbreviation } = props.pageData;

const ALL_COMMUNITIES_SOURCE_ID = "all-communities";
const ALL_COMMUNITIES_LAYER_ID = "all-communities-fill";
const ALL_COMMUNITIES_OUTLINE_ID = "all-communities-outline";
const HIGHLIGHT_SOURCE_ID = "highlighted-community";
const SELECTED_SOURCE_ID = "selected-communities";

const mapContainer = ref(null);
let map = null;
const referenceLayers = useReferenceLayers(() => map, {
  stateAbbreviation,
  mapboxAccountName: props.pageData.mapbox_account_name,
});

const searchText = ref("");
const selectedEntryIds = reactive(new Set());
// the list follows the map view unless this is switched off
const isSearchingWhileMoving = ref(true);
// null until the map has a view to filter by
const entryIdsInView = ref(null);
const communityBeingReported = ref(null);
const isReferenceReady = ref(false);
const openSections = ref(["communities"]);
const isReportOpen = ref(false);
const isReportSentOpen = ref(false);

function reportCommunity(community) {
  communityBeingReported.value = community;
  isReportOpen.value = true;
}

const searchableTextByEntryId = new Map(
  communities.map((community) => [community.entry_id, Object.values(community).flat().join(" ").toLowerCase()])
);

const listedCommunities = computed(() =>
  communities.filter(
    (community) =>
      searchableTextByEntryId.get(community.entry_id).includes(searchText.value.toLowerCase()) &&
      (!isSearchingWhileMoving.value || !entryIdsInView.value || entryIdsInView.value.has(community.entry_id))
  )
);

/** Large maps get fainter fills so that overlapping communities stay readable. */
function fillOpacityFor(community) {
  if (communities.length < 25) return 0.15;
  const { census_block_count: blocks, block_group_count: blockGroups } = community;
  if (blocks > 900 || blockGroups > 100) return 0.045;
  if (blocks > 600 || blockGroups > 50) return 0.06;
  if (blocks > 300 || blockGroups > 15) return 0.09;
  return 0.12;
}

function featureCollectionOf(matchingCommunities) {
  return {
    type: "FeatureCollection",
    features: matchingCommunities
      .filter((community) => community.geometry)
      .map((community) => ({
        type: "Feature",
        geometry: community.geometry,
        properties: { entry_id: community.entry_id, fill_opacity: fillOpacityFor(community) },
      })),
  };
}

function addCommunityLayers() {
  const firstLabelLayerId = findFirstLabelLayerId(map);
  const addSource = (sourceId, matchingCommunities) =>
    map.addSource(sourceId, {
      type: "geojson",
      data: featureCollectionOf(matchingCommunities),
      maxzoom: 10,
      tolerance: 3.5,
    });
  const addFill = (layerId, sourceId, opacity) =>
    map.addLayer(
      { id: layerId, type: "fill", source: sourceId, paint: { "fill-color": COMMUNITY_FILL_COLOR, "fill-opacity": opacity } },
      firstLabelLayerId
    );

  const addOutline = (layerId, sourceId, paint) =>
    map.addLayer(
      { id: layerId, type: "line", source: sourceId, layout: { "line-join": "round" }, paint: { "line-color": COMMUNITY_OUTLINE_COLOR, ...paint } },
      firstLabelLayerId
    );
  const thinOutline = { "line-width": ["interpolate", ["linear"], ["zoom"], 5, 0.5, 12, 1.5], "line-opacity": 0.6 };

  addSource(ALL_COMMUNITIES_SOURCE_ID, communities);
  addFill(ALL_COMMUNITIES_LAYER_ID, ALL_COMMUNITIES_SOURCE_ID, ["get", "fill_opacity"]);
  addOutline(ALL_COMMUNITIES_OUTLINE_ID, ALL_COMMUNITIES_SOURCE_ID, thinOutline);
  addSource(SELECTED_SOURCE_ID, []);
  addFill("selected-communities-fill", SELECTED_SOURCE_ID, 0.2);
  addOutline("selected-communities-outline", SELECTED_SOURCE_ID, { "line-width": 2 });
  addSource(HIGHLIGHT_SOURCE_ID, []);
  addFill("highlighted-community-fill", HIGHLIGHT_SOURCE_ID, 0.3);
  addOutline("highlighted-community-outline", HIGHLIGHT_SOURCE_ID, { "line-width": 3 });
}

function highlightCommunity(community) {
  map.getSource(HIGHLIGHT_SOURCE_ID)?.setData(featureCollectionOf(community ? [community] : []));
}

function zoomToCommunity(community) {
  if (community.geometry) map.fitBounds(boundsOfGeometry(community.geometry), { padding: 100 });
}

function showOnlySelectedCommunities() {
  map.getSource(SELECTED_SOURCE_ID).setData(
    featureCollectionOf(communities.filter((community) => selectedEntryIds.has(community.entry_id)))
  );
  for (const layerId of [ALL_COMMUNITIES_LAYER_ID, ALL_COMMUNITIES_OUTLINE_ID]) {
    map.setLayoutProperty(layerId, "visibility", selectedEntryIds.size ? "none" : "visible");
  }
}

function toggleSelected(entryId, isSelected) {
  if (isSelected) selectedEntryIds.add(entryId);
  else selectedEntryIds.delete(entryId);
  showOnlySelectedCommunities();
}

function showAllCommunities() {
  selectedEntryIds.clear();
  showOnlySelectedCommunities();
}

const boundsByEntryId = new Map(
  communities.filter((community) => community.geometry).map((community) => [community.entry_id, boundsOfGeometry(community.geometry)])
);

/** Goes by each community's bounding box, so unticked communities stay listed. */
function refreshEntryIdsInView() {
  const view = map.getBounds();
  const isInView = (bounds) =>
    bounds.getWest() <= view.getEast() &&
    bounds.getEast() >= view.getWest() &&
    bounds.getSouth() <= view.getNorth() &&
    bounds.getNorth() >= view.getSouth();
  entryIdsInView.value = new Set([...boundsByEntryId].filter(([, bounds]) => isInView(bounds)).map(([entryId]) => entryId));
}

// matches of the search that have a shape, so could be brought into view
const mappedMatches = computed(() =>
  communities.filter(
    (community) =>
      boundsByEntryId.has(community.entry_id) &&
      searchableTextByEntryId.get(community.entry_id).includes(searchText.value.toLowerCase())
  )
);

function zoomToAll() {
  const bounds = new maplibregl.LngLatBounds();
  for (const community of mappedMatches.value) bounds.extend(boundsByEntryId.get(community.entry_id));
  map.fitBounds(bounds, { padding: 60, maxZoom: 14 });
}

function toggleSearchWhileMoving() {
  isSearchingWhileMoving.value = !isSearchingWhileMoving.value;
}

/** Outlines every community under the pointer and names them beside it. */
function showCommunitiesOnHover() {
  const popup = new maplibregl.Popup({ closeButton: false, closeOnClick: false, anchor: "bottom", offset: 12 });
  let shownKey = "";
  const show = (found, lngLat) => {
    const key = found.map((community) => community.entry_id).join();
    if (key !== shownKey) {
      shownKey = key;
      map.getSource(HIGHLIGHT_SOURCE_ID).setData(featureCollectionOf(found));
      const names = document.createElement("div");
      for (const community of found) {
        names.appendChild(document.createElement("div")).textContent = community.name;
      }
      popup.setDOMContent(names);
    }
    if (found.length) popup.setLngLat(lngLat).addTo(map);
    else popup.remove();
  };
  map.on("mousemove", (event) => {
    const layers = [ALL_COMMUNITIES_LAYER_ID, "selected-communities-fill"];
    const ids = new Set(map.queryRenderedFeatures(event.point, { layers }).map((feature) => feature.properties.entry_id));
    show(communities.filter((community) => ids.has(community.entry_id)), event.lngLat);
  });
  map.on("mouseout", () => show([]));
}

/** The state map's export is a POST because it sends the list of selected communities. */
async function exportStateCommunities(fileType) {
  const response = await fetch(`${props.pageData.multi_export_link}/${fileType}/`, {
    method: "POST",
    headers: { "X-CSRFToken": csrfToken() },
    body: new URLSearchParams({
      cois: JSON.stringify(selectedEntryIds.size ? [...selectedEntryIds] : ["all"]),
    }),
  });
  if (!response.ok) throw new Error(`Export failed with status ${response.status}`);
  const downloadLink = document.createElement("a");
  downloadLink.href = URL.createObjectURL(await response.blob());
  downloadLink.download = `${props.pageData.export_file_name}.${fileType === "geo" ? "geojson" : "csv"}`;
  downloadLink.click();
  URL.revokeObjectURL(downloadLink.href);
}

const EXPORTS = [
  ["geo", "export_geojson"],
  ["csv", "export_csv"],
];

function uploadDistrictPlan(files) {
  referenceLayers.uploadDistrictPlan({ target: { files: [files].flat().filter(Boolean) } });
}

function returnToMapAfterReport() {
  window.location.href = window.location.href.split("#")[0];
}

onMounted(() => {
  map = createMapboxStyledMap({
    container: mapContainer.value,
    mapboxStyleUrl: LIGHT_BASEMAP_URL,
    accessToken: props.pageData.mapbox_access_token,
  });
  addStandardMapControls(map, props.pageData.mapbox_access_token);
  map.on("load", () => {
    referenceLayers.addToMap();
    addCommunityLayers();
    showCommunitiesOnHover();
    map.on("moveend", refreshEntryIdsInView);
    refreshEntryIdsInView();
    isReferenceReady.value = true;
    const { center_longitude: longitude, center_latitude: latitude } = props.pageData;
    if (longitude !== null) {
      map.flyTo({ center: [longitude, latitude], zoom: 9, essential: true });
    } else {
      // statesLngLat is a lookup table from states.js
      map.flyTo({ center: statesLngLat[stateAbbreviation.toUpperCase()], zoom: 5, essential: true });
    }
  });
  if (window.location.hash === "#reportSubmitted") isReportSentOpen.value = true;
});
onUnmounted(() => map.remove());
</script>

<template>
  <AppShell>
    <VRow class="ma-0 ga-0">
      <VCol cols="12" md="4" class="pa-0 map-sidebar">
        <div class="pa-3 text-center">
          <h4 class="text-headline-small">
            {{ pageData.title }}
            <img v-if="pageData.verified_badge_url" class="verified-logo" :src="pageData.verified_badge_url" alt="verified check mark" />
          </h4>
          <p v-if="pageData.drive_name">{{ pageData.drive_name }}</p>
          <div class="d-none d-sm-flex flex-wrap justify-center ga-2 my-3">
            <template v-for="[fileType, exportKey] in EXPORTS" :key="fileType">
              <VBtn v-if="!pageData.is_signed_in" variant="outlined" color="brand" rounded="pill" :href="pageData.login_url">{{ t(exportKey) }}</VBtn>
              <VBtn v-else-if="pageData.export_uses_selection" variant="outlined" color="brand" rounded="pill" @click="exportStateCommunities(fileType)">{{ t(exportKey) }}</VBtn>
              <VBtn v-else variant="outlined" color="brand" rounded="pill" :href="`${pageData.multi_export_link}/${fileType}/`" download>{{ t(exportKey) }}</VBtn>
            </template>
          </div>
          <VTextField v-model="searchText" :placeholder="t('search_placeholder')" :aria-label="t('search_placeholder')" variant="outlined" density="compact" hide-details />
        </div>

        <VExpansionPanels v-model="openSections" multiple variant="accordion">
          <template v-if="isReferenceReady">
            <VExpansionPanel value="layers" :title="t('data_layers')" elevation="0">
              <VExpansionPanelText>
                <LayerSwitches :options="referenceLayers.boundaryLayers" :selected-id="referenceLayers.selection.boundaryLayerId" @select="referenceLayers.selectBoundaryLayer" />
                <VFileInput class="mt-3" :label="t('upload_district_plan')" accept=".geojson" variant="outlined" density="compact" hide-details @update:model-value="uploadDistrictPlan" />
              </VExpansionPanelText>
            </VExpansionPanel>
            <VExpansionPanel value="elections" :title="t('election_data')" elevation="0">
              <VExpansionPanelText>
                <LayerSwitches :options="referenceLayers.elections" :selected-id="referenceLayers.selection.electionId" @select="referenceLayers.selectElection" />
                <b v-if="!referenceLayers.elections.length">{{ t("no_election_data") }}</b>
              </VExpansionPanelText>
            </VExpansionPanel>
            <VExpansionPanel value="demographics" :title="t('demographic_data')" elevation="0">
              <VExpansionPanelText>
                <p><b>{{ t("demographic_explanation") }}</b></p>
                <LayerSwitches :options="referenceLayers.demographics" :selected-id="referenceLayers.selection.demographicId" @select="referenceLayers.selectDemographic" />
              </VExpansionPanelText>
            </VExpansionPanel>
          </template>

          <VExpansionPanel value="communities" elevation="0">
            <VExpansionPanelTitle>{{ t("communities") }}</VExpansionPanelTitle>
            <VExpansionPanelText v-if="communities.length">
              <div class="d-flex justify-space-between text-body-2 mb-2">
                <span>{{ t("community_information") }}</span>
                <span>{{ t("only_show") }}</span>
              </div>
              <div
                v-for="community in listedCommunities"
                :key="community.entry_id"
                class="community-row d-flex align-center ga-2 py-3"
                @mouseenter="highlightCommunity(community)"
                @mouseleave="highlightCommunity(null)"
                @click="zoomToCommunity(community)"
              >
                <div class="flex-grow-1 community-summary">
                  <a class="text-uppercase" :href="community.submission_url">{{ community.name }}</a>
                  <div class="d-flex flex-wrap ga-1 mt-1">
                    <VChip v-if="community.organization_name" color="brand" size="small">{{ community.organization_name }}</VChip>
                    <VChip v-if="community.drive_name" size="small">{{ community.drive_name }}</VChip>
                    <VChip v-if="community.is_hidden" color="error" size="small">{{ t("hidden") }}</VChip>
                    <VChip v-if="community.is_private" color="brand" size="small">{{ t("private") }}</VChip>
                  </div>
                  <div v-if="community.author_name" class="text-caption text-medium-emphasis">{{ community.author_name }}</div>
                  <CommunityTestimony :community="community">
                    <div class="text-medium-emphasis">{{ community.created_date }}</div>
                    <div v-if="community.population > 0"><b>{{ t("population") }}</b> {{ community.population }}</div>
                    <div class="d-flex flex-wrap ga-1">
                      <VChip v-for="tag in community.tags" :key="tag" color="brand" size="x-small">{{ tag }}</VChip>
                    </div>
                  </CommunityTestimony>
                  <VBtn v-if="pageData.report" variant="text" size="small" color="error" class="px-0" @click.stop="reportCommunity(community)">{{ t("report") }}</VBtn>
                </div>
                <span @click.stop>
                  <VCheckboxBtn :model-value="selectedEntryIds.has(community.entry_id)" color="brand" :aria-label="t('only_show')" @update:model-value="toggleSelected(community.entry_id, $event)" />
                </span>
              </div>
              <div v-if="!listedCommunities.length && mappedMatches.length" class="text-center py-4" role="status">
                <p class="text-medium-emphasis mb-3">{{ t("no_communities_in_view") }}</p>
                <VBtn variant="outlined" color="brand" rounded="pill" @click="zoomToAll">{{ t("zoom_to_all") }}</VBtn>
              </div>
              <div class="text-right">
                <VBtn variant="text" color="brand" @click="showAllCommunities">{{ t("show_all") }}</VBtn>
              </div>
              <span class="text-caption text-medium-emphasis">{{ listedCommunities.length }} {{ t("communities") }}</span>
            </VExpansionPanelText>
          </VExpansionPanel>
        </VExpansionPanels>
      </VCol>

      <VCol cols="12" md="8" class="pa-0 side-map position-relative">
        <div id="map" ref="mapContainer" class="map-visualization"></div>
        <MapLegend class="above-search-button" :reference-layers="referenceLayers" />
        <VBtn class="search-moving" rounded="pill" :color="isSearchingWhileMoving ? 'brand' : undefined" @click="toggleSearchWhileMoving">
          {{ t("search_while_moving") }}
        </VBtn>
      </VCol>
    </VRow>

    <template v-if="pageData.report">
      <VDialog v-model="isReportOpen" max-width="500">
        <VCard :title="t('report_title')">
          <form method="post" action="/report/">
            <input type="hidden" name="csrfmiddlewaretoken" :value="csrfToken()" />
            <input type="hidden" name="org_slug" :value="pageData.report.organization_slug" />
            <input type="hidden" name="drive_slug" :value="pageData.report.drive_slug" />
            <input type="hidden" name="cid" :value="communityBeingReported?.report_id" />
            <VCardText>
              {{ t("report_explanation") }}
              <p v-if="pageData.report.hides_community">{{ t("report_as_administrator") }}</p>
              <input v-if="pageData.report.reporter_email" type="hidden" name="email" :value="pageData.report.reporter_email" />
              <VTextField v-else class="mt-3" type="email" name="email" :label="t('email_address')" variant="outlined" required />
            </VCardText>
            <VCardActions>
              <VBtn class="ml-auto" @click="isReportOpen = false">{{ t("cancel") }}</VBtn>
              <VBtn type="submit" color="error" variant="flat">{{ t("send_report") }}</VBtn>
            </VCardActions>
          </form>
        </VCard>
      </VDialog>
      <VDialog v-model="isReportSentOpen" max-width="500" persistent>
        <VCard :title="t('report_thanks')">
          <VCardText>{{ t("report_received") }}</VCardText>
          <VCardActions>
            <VBtn class="ml-auto" @click="returnToMapAfterReport">OK</VBtn>
          </VCardActions>
        </VCard>
      </VDialog>
    </template>
  </AppShell>
</template>

<style>
.map-sidebar {
  max-height: calc(100vh - 86px);
  overflow-y: auto;
}

.community-row {
  cursor: pointer;
  border-bottom: 1px solid rgba(0, 0, 0, 0.08);
}

.map-legend.above-search-button {
  bottom: 5rem;
}

.search-moving {
  position: absolute;
  bottom: 2rem;
  left: 1rem;
}
</style>
