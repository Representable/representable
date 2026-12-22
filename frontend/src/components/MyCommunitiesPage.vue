<script setup>
/* The signed-in visitor's own communities, with a delete button for each. */
import { onMounted, onUnmounted, reactive, ref } from "vue";
import { useI18n } from "vue-i18n";
import { addStandardMapControls, boundsOfGeometry, createMapboxStyledMap } from "../map/create_map.js";
import CommunityTestimony from "./CommunityTestimony.vue";

const props = defineProps({ pageData: { type: Object, required: true } });
const { t } = useI18n();
const { communities } = props.pageData;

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
  map.setPaintProperty(fillLayerId(entryId), "fill-opacity", isHovered ? 0.5 : 0.15);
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

function zoomToCommunity(community) {
  map.fitBounds(boundsOfGeometry(community.geometry), { padding: 100 });
}

onMounted(() => {
  if (!communities.length) return;
  map = createMapboxStyledMap({
    container: mapContainer.value,
    mapboxStyleUrl: "mapbox://styles/mapbox/light-v9",
    accessToken: props.pageData.mapbox_access_token,
  });
  addStandardMapControls(map, props.pageData.mapbox_access_token);
  map.on("load", () => {
    for (const community of communities) {
      const sourceId = fillLayerId(community.entry_id);
      map.addSource(sourceId, { type: "geojson", data: { type: "Feature", geometry: community.geometry, properties: {} } });
      map.addLayer({ id: sourceId, type: "fill", source: sourceId, paint: { "fill-color": "rgb(110, 178, 181)", "fill-opacity": 0.15 } });
      map.addLayer({ id: outlineLayerId(community.entry_id), type: "line", source: sourceId, paint: { "line-color": "rgba(0,0,0,0.2)", "line-width": 2 } });
    }
    zoomToCommunity(communities[0]);
  });
});
onUnmounted(() => map?.remove());
</script>

<template>
  <div class="container-fluid">
    <div class="row row-wide">
      <div class="col-md-6 col-wide mb-3">
        <div v-if="pageData.was_already_deleted" class="alert alert-warning" role="alert">{{ t('already_deleted') }}</div>
        <div v-if="communities.length" class="communities-menu container-fluid px-3 pt-3">
          <div class="row">
            <div class="col-7 col-lg-8">{{ t('community_information') }}</div>
            <div class="col-3 col-lg-2 text-center">{{ t('action') }}</div>
            <div class="col-2 text-center">{{ t('show') }}</div>
          </div>
          <hr />
          <div
            v-for="community in communities"
            :key="community.entry_id"
            class="row community-review-span mb-4 py-3"
            @mouseenter="setHovered(community, true)"
            @mouseleave="setHovered(community, false)"
            @click="zoomToCommunity(community)"
          >
            <div class="col-7 col-lg-8">
              <span class="text-uppercase entry-name"><a :href="community.submission_url">{{ community.name }}</a></span>
              <hr class="my-1" />
              <template v-if="community.organization_name"><span class="badge badge-pill badge-primary">{{ community.organization_name }}</span><br /></template>
              <template v-if="community.drive_name"><span class="badge badge-pill badge-secondary">{{ community.drive_name }}</span><br /></template>
              <CommunityTestimony :community="community" />
            </div>
            <div class="col-3 col-lg-2 text-center my-auto">
              <form method="post" @click.stop>
                <input type="hidden" name="csrfmiddlewaretoken" :value="pageData.csrf_token" />
                <input type="hidden" name="c_id" :value="community.entry_id" />
                <button type="submit" class="btn btn-danger">{{ t('delete') }}</button>
              </form>
            </div>
            <div class="col-2 text-center my-auto">
              <input type="checkbox" :checked="!hiddenEntryIds.has(community.entry_id)" @click.stop @change="setShown(community, $event.target.checked)" />
            </div>
          </div>
        </div>
        <div v-else class="jumbotron">
          <h3 class="font-weight-light">{{ t('no_entries') }}</h3>
          <p class="font-weight-light"><a href="/state_selection">{{ t('add_your_community') }}</a></p>
        </div>
      </div>
      <div class="col-md-6 col-map col-wide">
        <div id="map" ref="mapContainer" class="map-visualization"></div>
      </div>
    </div>
  </div>
</template>
