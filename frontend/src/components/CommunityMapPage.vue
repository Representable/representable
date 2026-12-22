<script setup>
/* The state map and the organization / drive map: a searchable list beside every community's outline. */
import { computed, onMounted, onUnmounted, reactive, ref } from "vue";
import { useI18n } from "vue-i18n";
import {
  addStandardMapControls,
  boundsOfGeometry,
  createMapboxStyledMap,
  findFirstLabelLayerId,
} from "../map/create_map.js";
import { useReferenceLayers } from "../map/use_reference_layers.js";
import LayerSwitches from "./LayerSwitches.vue";
import CommunityTestimony from "./CommunityTestimony.vue";

const props = defineProps({ pageData: { type: Object, required: true } });
const { t } = useI18n();
const { communities, state_abbreviation: stateAbbreviation } = props.pageData;

const COMMUNITY_FILL_COLOR = "rgb(110, 178, 181)";
const ALL_COMMUNITIES_SOURCE_ID = "all-communities";
const ALL_COMMUNITIES_LAYER_ID = "all-communities-fill";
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
const isSearchingWhileMoving = ref(false);
const entryIdsInView = ref(new Set());
const communityBeingReported = ref(null);
const isReferenceReady = ref(false);
const openSections = reactive({ layers: false, elections: false, demographics: false, communities: true });

const searchableTextByEntryId = new Map(
  communities.map((community) => [community.entry_id, Object.values(community).flat().join(" ").toLowerCase()])
);

const listedCommunities = computed(() =>
  communities.filter(
    (community) =>
      searchableTextByEntryId.get(community.entry_id).includes(searchText.value.toLowerCase()) &&
      (!isSearchingWhileMoving.value || entryIdsInView.value.has(community.entry_id))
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

  addSource(ALL_COMMUNITIES_SOURCE_ID, communities);
  addFill(ALL_COMMUNITIES_LAYER_ID, ALL_COMMUNITIES_SOURCE_ID, ["get", "fill_opacity"]);
  addSource(SELECTED_SOURCE_ID, []);
  addFill("selected-communities-fill", SELECTED_SOURCE_ID, 0.15);
  addSource(HIGHLIGHT_SOURCE_ID, []);
  addFill("highlighted-community-fill", HIGHLIGHT_SOURCE_ID, 0.15);
  map.addLayer({
    id: "highlighted-community-outline",
    type: "line",
    source: HIGHLIGHT_SOURCE_ID,
    paint: { "line-color": "#808080", "line-width": 2 },
  });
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
  map.setLayoutProperty(ALL_COMMUNITIES_LAYER_ID, "visibility", selectedEntryIds.size ? "none" : "visible");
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

function refreshEntryIdsInView() {
  entryIdsInView.value = new Set(map.queryRenderedFeatures().map((feature) => feature.properties.entry_id));
}

function toggleSearchWhileMoving() {
  isSearchingWhileMoving.value = !isSearchingWhileMoving.value;
  if (isSearchingWhileMoving.value) {
    refreshEntryIdsInView();
    map.on("moveend", refreshEntryIdsInView);
  } else {
    map.off("moveend", refreshEntryIdsInView);
  }
}

/** The state map's export is a POST because it sends the list of selected communities. */
async function exportStateCommunities(fileType) {
  const response = await fetch(`${props.pageData.multi_export_link}/${fileType}/`, {
    method: "POST",
    headers: { "X-CSRFToken": props.pageData.csrf_token },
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

function returnToMapAfterReport() {
  window.location.href = window.location.href.split("#")[0];
}

onMounted(() => {
  map = createMapboxStyledMap({
    container: mapContainer.value,
    mapboxStyleUrl: "mapbox://styles/districter-team/ckrp8nt8q0knn19lscssui7aq",
    accessToken: props.pageData.mapbox_access_token,
  });
  addStandardMapControls(map, props.pageData.mapbox_access_token);
  map.on("load", () => {
    referenceLayers.addToMap();
    addCommunityLayers();
    isReferenceReady.value = true;
    const { center_longitude: longitude, center_latitude: latitude } = props.pageData;
    if (longitude !== null) {
      map.flyTo({ center: [longitude, latitude], zoom: 9, essential: true });
    } else {
      // statesLngLat is a lookup table from states.js
      map.flyTo({ center: statesLngLat[stateAbbreviation.toUpperCase()], zoom: 5, essential: true });
    }
  });
  if (window.location.hash === "#reportSubmitted") $("#reportSubmitted").modal("show");
});
onUnmounted(() => map.remove());
</script>

<template>
  <div class="container-fluid">
    <div class="row row-wide">
      <div class="col-md-4 col-wide">
        <nav id="menu">
          <div class="sidenav">
            <div class="accordion" id="accordionExample">
              <div class="card">
                <div class="my-1">
                  <h4 class="font-weight-light text-center my-2">
                    {{ pageData.title }}
                    <img v-if="pageData.verified_badge_url" class="verified-logo" :src="pageData.verified_badge_url" alt="verified check mark" />
                  </h4>
                  <p v-if="pageData.drive_name" class="font-weight-light text-center">{{ pageData.drive_name }}</p>
                </div>
                <div class="row justify-content-center">
                  <template v-for="[fileType, exportKey] in [['geo', 'export_geojson'], ['csv', 'export_csv']]" :key="fileType">
                    <a v-if="!pageData.is_signed_in" class="mb-2 btn btn-outline-primary btn-canvas mx-auto d-none d-sm-block" :href="pageData.login_url">{{ t(exportKey) }}</a>
                    <button v-else-if="pageData.export_uses_selection" type="button" class="mb-2 btn btn-outline-primary btn-canvas mx-auto d-none d-sm-block" @click="exportStateCommunities(fileType)">{{ t(exportKey) }}</button>
                    <a v-else class="mb-2 btn btn-outline-primary btn-canvas mx-auto d-none d-sm-block" :href="`${pageData.multi_export_link}/${fileType}/`" download>{{ t(exportKey) }}</a>
                  </template>
                </div>
                <input id="search-comm" v-model="searchText" class="m-2 p-2 rounded border border-secondary" type="text" :placeholder="t('search_placeholder')" />

                <template v-if="isReferenceReady">
                  <button type="button" class="viz-dropdown btn btn-light font-weight-light w-100" @click="openSections.layers = !openSections.layers">
                    {{ t('data_layers') }} <i class="fas fa-caret-down" :class="{ 'flipY-inplace': openSections.layers }"></i>
                  </button>
                  <div v-show="openSections.layers" class="font-weight-light text-uppercase small">
                    <LayerSwitches id-prefix="boundary" :options="referenceLayers.boundaryLayers" :selected-id="referenceLayers.selection.boundaryLayerId" @select="referenceLayers.selectBoundaryLayer" />
                    <hr />
                    <label for="district-plan-file" class="btn-link">{{ t('upload_district_plan') }}</label>
                    <input id="district-plan-file" type="file" accept=".geojson" @change="referenceLayers.uploadDistrictPlan" />
                  </div>

                  <button type="button" class="viz-dropdown btn btn-light font-weight-light w-100" @click="openSections.elections = !openSections.elections">
                    {{ t('election_data') }} <i class="fas fa-caret-down" :class="{ 'flipY-inplace': openSections.elections }"></i>
                  </button>
                  <div v-show="openSections.elections" class="font-weight-light text-uppercase small">
                    <LayerSwitches id-prefix="election" :options="referenceLayers.elections" :selected-id="referenceLayers.selection.electionId" @select="referenceLayers.selectElection" />
                    <b v-if="!referenceLayers.elections.length">{{ t('no_election_data') }}</b>
                  </div>

                  <button type="button" class="viz-dropdown btn btn-light font-weight-light w-100" @click="openSections.demographics = !openSections.demographics">
                    {{ t('demographic_data') }} <i class="fas fa-caret-down" :class="{ 'flipY-inplace': openSections.demographics }"></i>
                  </button>
                  <div v-show="openSections.demographics" class="font-weight-light text-uppercase small">
                    <p><b>{{ t('demographic_explanation') }}</b></p>
                    <LayerSwitches id-prefix="demographic" :options="referenceLayers.demographics" :selected-id="referenceLayers.selection.demographicId" @select="referenceLayers.selectDemographic" />
                  </div>
                </template>
              </div>

              <div class="items">
                <button type="button" class="viz-dropdown btn btn-light font-weight-light w-100" @click="openSections.communities = !openSections.communities">
                  {{ t('communities') }} <i class="fas fa-caret-down" :class="{ 'flipY-inplace': openSections.communities }"></i>
                </button>
                <div v-if="communities.length" v-show="openSections.communities" class="container-fluid py-3 p-0">
                  <div class="row px-3">
                    <div class="col-8 col-xl-9">{{ t('community_information') }}</div>
                    <div class="col-4 col-xl-3 text-xl-right text-center">{{ t('only_show') }}</div>
                  </div>
                  <hr />
                  <div id="map-cois">
                    <div
                      v-for="community in listedCommunities"
                      :key="community.entry_id"
                      class="row community-review-span py-3 px-3"
                      @mouseenter="highlightCommunity(community)"
                      @mouseleave="highlightCommunity(null)"
                      @click="zoomToCommunity(community)"
                    >
                      <div class="col-8 col-xl-10">
                        <span class="text-uppercase entry-name"><a :href="community.submission_url">{{ community.name }}</a></span>
                        <hr class="my-1" />
                        <template v-if="community.organization_name"><span class="badge badge-pill badge-primary">{{ community.organization_name }}</span><br /></template>
                        <template v-if="community.drive_name"><span class="badge badge-pill badge-secondary">{{ community.drive_name }}</span><br /></template>
                        <template v-if="community.is_hidden"><span class="badge badge-pill badge-danger">{{ t('hidden') }}</span><br /></template>
                        <template v-if="community.is_private"><span class="badge badge-pill badge-primary">{{ t('private') }}</span><br /></template>
                        <span v-if="community.author_name" class="small text-muted">{{ community.author_name }}<br /></span>
                        <a v-if="pageData.report" class="small float-right mt-2 text-danger" role="button" tabindex="0" data-toggle="modal" data-target="#sendReport" @click="communityBeingReported = community">
                          {{ t('report') }}
                        </a>
                        <CommunityTestimony :community="community">
                          <span class="small">
                            <span class="text-muted">{{ community.created_date }}</span><br />
                            <template v-if="community.population > 0"><b>{{ t('population') }}</b> {{ community.population }}<br /></template>
                            <template v-if="community.tags.length">
                              <span v-for="tag in community.tags" :key="tag" class="badge badge-pill badge-primary">{{ tag }}</span><br />
                            </template>
                          </span>
                        </CommunityTestimony>
                      </div>
                      <div class="col-4 col-xl-2 my-auto text-center">
                        <input type="checkbox" class="map-checkbox" :checked="selectedEntryIds.has(community.entry_id)" @click.stop @change="toggleSelected(community.entry_id, $event.target.checked)" />
                      </div>
                    </div>
                  </div>
                  <div class="row px-3 justify-content-end">
                    <button type="button" class="btn btn-link" @click="showAllCommunities">{{ t('show_all') }}</button>
                  </div>
                  <div class="row px-3">
                    <span class="mx-3 small text-muted">{{ listedCommunities.length }} {{ t('communities') }}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </nav>
      </div>
      <div class="col-md-8 col-map col-wide">
        <div id="map" ref="mapContainer" class="map-visualization"></div>
        <button type="button" class="btn btn-outline-secondary mapping-icon mapping-btn py-2 m-1 rounded" :class="{ active: isSearchingWhileMoving }" @click="toggleSearchWhileMoving">
          {{ t('search_while_moving') }}
        </button>
      </div>
    </div>
  </div>

  <template v-if="pageData.report">
    <div id="sendReport" class="modal fade" tabindex="-1" role="dialog" aria-hidden="true">
      <div class="modal-dialog" role="document">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">{{ t('report_title') }}</h5>
            <button type="button" class="close" data-dismiss="modal" aria-label="Close"><span aria-hidden="true">&times;</span></button>
          </div>
          <form method="post" action="/report/">
            <input type="hidden" name="csrfmiddlewaretoken" :value="pageData.csrf_token" />
            <input type="hidden" name="org_slug" :value="pageData.report.organization_slug" />
            <input type="hidden" name="drive_slug" :value="pageData.report.drive_slug" />
            <input type="hidden" name="cid" :value="communityBeingReported?.report_id" />
            <div class="modal-body">
              {{ t('report_explanation') }}
              <p v-if="pageData.report.hides_community">{{ t('report_as_administrator') }}</p>
              <input v-if="pageData.report.reporter_email" type="hidden" name="email" :value="pageData.report.reporter_email" />
              <label v-else class="d-block">{{ t('email_address') }} <input type="email" name="email" required /></label>
            </div>
            <div class="modal-footer">
              <button type="button" class="btn btn-light" data-dismiss="modal">{{ t('cancel') }}</button>
              <button type="submit" class="btn btn-danger">{{ t('send_report') }}</button>
            </div>
          </form>
        </div>
      </div>
    </div>
    <div id="reportSubmitted" class="modal fade" tabindex="-1" role="dialog" aria-hidden="true">
      <div class="modal-dialog" role="document">
        <div class="modal-content">
          <div class="modal-header"><h5 class="modal-title">{{ t('report_thanks') }}</h5></div>
          <div class="modal-body">{{ t('report_received') }}</div>
          <div class="modal-footer">
            <button type="button" class="btn btn-primary" data-dismiss="modal" @click="returnToMapAfterReport">OK</button>
          </div>
        </div>
      </div>
    </div>
  </template>
</template>
