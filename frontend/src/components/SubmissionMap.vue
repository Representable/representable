<script setup>
/* One community's outline, with the reference layer switches above it. */
import { onMounted, onUnmounted, reactive, ref } from "vue";
import { useI18n } from "vue-i18n";
import { addStandardMapControls, boundsOfGeometry, createMapboxStyledMap } from "../map/create_map.js";
import { useReferenceLayers } from "../map/use_reference_layers.js";
import LayerSwitches from "./LayerSwitches.vue";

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
const openPanels = reactive(new Set());
const PANELS = [
  { id: "layers", titleKey: "data_layers", options: referenceLayers.boundaryLayers, selectionKey: "boundaryLayerId", select: referenceLayers.selectBoundaryLayer },
  { id: "elections", titleKey: "election_data", options: referenceLayers.elections, selectionKey: "electionId", select: referenceLayers.selectElection },
  { id: "demographics", titleKey: "demographics", options: referenceLayers.demographics, selectionKey: "demographicId", select: referenceLayers.selectDemographic },
];

function togglePanel(panelId) {
  if (!openPanels.delete(panelId)) openPanels.add(panelId);
}

onMounted(() => {
  map = createMapboxStyledMap({
    container: mapContainer.value,
    mapboxStyleUrl: "mapbox://styles/districter-team/ckdfv8riy0uf51hqu1g7qjrha",
    accessToken: props.pageData.mapbox_access_token,
    // needed to copy the map into the PDF
    canvasContextAttributes: { preserveDrawingBuffer: true },
  });
  addStandardMapControls(map, props.pageData.mapbox_access_token);
  map.on("load", () => {
    referenceLayers.addToMap();
    isReferenceReady.value = true;
    map.addSource("community", { type: "geojson", data: { type: "Feature", geometry, properties: {} } });
    map.addLayer({ id: "community-fill", type: "fill", source: "community", paint: { "fill-color": "rgba(110, 178, 181,0.30)" } });
    map.addLayer({ id: "community-outline", type: "line", source: "community", paint: { "line-color": "rgba(0, 0, 0,0.2)", "line-width": 2 } });

    const communityBounds = boundsOfGeometry(geometry);
    map.fitBounds(communityBounds, { padding: COMMUNITY_PADDING });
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
  <div class="row">
    <template v-if="isReferenceReady">
      <div v-for="panel in PANELS" :key="panel.id" class="col mb-3 px-1">
        <button type="button" class="btn filter-btn rounded w-100 px-2" @click="togglePanel(panel.id)">
          {{ t(panel.titleKey) }} <i class="fas ml-2 filter-sign" :class="openPanels.has(panel.id) ? 'fa-minus' : 'fa-plus'"></i>
        </button>
        <div v-show="openPanels.has(panel.id)" class="card border-0 rounded-lg p-2 font-weight-light text-uppercase small">
          <template v-if="panel.id === 'demographics'">
            <p v-if="pageData.population > 0"><b>{{ t('population') }}</b> {{ pageData.population }}</p>
            <p><b>{{ t('demographic_explanation') }}</b></p>
          </template>
          <LayerSwitches :id-prefix="panel.id" :options="panel.options" :selected-id="referenceLayers.selection[panel.selectionKey]" @select="panel.select" />
          <b v-if="!panel.options.length">{{ t('no_election_data') }}</b>
        </div>
      </div>
    </template>
  </div>
  <div class="row vh-50">
    <div id="map" ref="mapContainer" class="map-visualization p-0"></div>
  </div>
</template>
