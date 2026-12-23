<script setup>
/* One community's outline, with the reference layer switches above it. */
import { onMounted, onUnmounted, ref } from "vue";
import { useI18n } from "vue-i18n";
import { VExpansionPanel, VExpansionPanelText, VExpansionPanelTitle, VExpansionPanels } from "vuetify/components/VExpansionPanel";
import { VCol, VRow } from "vuetify/components/VGrid";
import { VSheet } from "vuetify/components/VSheet";
import {
  addStandardMapControls,
  boundsOfGeometry,
  COMMUNITY_FILL_COLOR,
  COMMUNITY_OUTLINE_COLOR,
  createMapboxStyledMap,
  findFirstLabelLayerId,
  LIGHT_BASEMAP_URL,
} from "../../map/create_map.js";
import { useReferenceLayers } from "../../map/use_reference_layers.js";
import LayerSwitches from "./LayerSwitches.vue";
import MapLegend from "./MapLegend.vue";

const props = defineProps({ pageData: { type: Object, required: true } });
const emit = defineEmits(["map-ready"]);
const { t } = useI18n();
const { geometry } = props.pageData;

const COMMUNITY_PADDING = { top: 20, bottom: 20, left: 50, right: 50 };

const mapContainer = ref(null);
let map = null;
const referenceLayers = useReferenceLayers(() => map, {
  stateAbbreviation: props.pageData.state_abbreviation,
  mapboxAccountName: props.pageData.mapbox_account_name,
});
const isReferenceReady = ref(false);
const PANELS = [
  { id: "layers", titleKey: "data_layers", options: referenceLayers.boundaryLayers, selectionKey: "boundaryLayerId", select: referenceLayers.selectBoundaryLayer },
  { id: "elections", titleKey: "election_data", options: referenceLayers.elections, selectionKey: "electionId", select: referenceLayers.selectElection },
  { id: "demographics", titleKey: "demographics", options: referenceLayers.demographics, selectionKey: "demographicId", select: referenceLayers.selectDemographic },
];

onMounted(() => {
  const communityBounds = boundsOfGeometry(geometry);
  map = createMapboxStyledMap({
    container: mapContainer.value,
    mapboxStyleUrl: LIGHT_BASEMAP_URL,
    accessToken: props.pageData.mapbox_access_token,
    // needed to copy the map into the PDF
    canvasContextAttributes: { preserveDrawingBuffer: true },
    // open already framed on the community
    bounds: communityBounds,
    fitBoundsOptions: { padding: COMMUNITY_PADDING },
  });
  addStandardMapControls(map, props.pageData.mapbox_access_token);
  map.on("load", () => {
    referenceLayers.addToMap();
    isReferenceReady.value = true;
    map.addSource("community", { type: "geojson", data: { type: "Feature", geometry, properties: {} } });
    const firstLabelLayerId = findFirstLabelLayerId(map);
    map.addLayer({ id: "community-fill", type: "fill", source: "community", paint: { "fill-color": COMMUNITY_FILL_COLOR, "fill-opacity": 0.25 } }, firstLabelLayerId);
    map.addLayer({ id: "community-outline", type: "line", source: "community", layout: { "line-join": "round" }, paint: { "line-color": COMMUNITY_OUTLINE_COLOR, "line-width": 2.5 } }, firstLabelLayerId);

    emit("map-ready", {
      map,
      center: communityBounds.getCenter(),
      fitToCommunity: () => map.fitBounds(communityBounds, { padding: COMMUNITY_PADDING, duration: 0 }),
    });
  });
});
onUnmounted(() => map.remove());
</script>

<template>
  <VRow v-if="isReferenceReady" density="compact" class="mb-1">
    <VCol v-for="panel in PANELS" :key="panel.id" cols="12" sm="4">
      <VExpansionPanels>
        <VExpansionPanel elevation="0">
          <VExpansionPanelTitle>{{ t(panel.titleKey) }}</VExpansionPanelTitle>
          <VExpansionPanelText>
            <template v-if="panel.id === 'demographics'">
              <p v-if="pageData.population > 0"><b>{{ t("population") }}</b> {{ pageData.population }}</p>
              <p><b>{{ t("demographic_explanation") }}</b></p>
            </template>
            <LayerSwitches :options="panel.options" :selected-id="referenceLayers.selection[panel.selectionKey]" @select="panel.select" />
            <b v-if="!panel.options.length">{{ t("no_election_data") }}</b>
          </VExpansionPanelText>
        </VExpansionPanel>
      </VExpansionPanels>
    </VCol>
  </VRow>
  <VSheet rounded="lg" class="overflow-hidden position-relative submission-map">
    <div ref="mapContainer" class="map-visualization"></div>
    <MapLegend :reference-layers="referenceLayers" />
  </VSheet>
</template>

<style>
.submission-map {
  height: 60vh;
}
</style>
