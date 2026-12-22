/*
 * Layers drawn under the communities for context: political boundaries,
 * precinct election results, census demographics, and uploaded district plans.
 * ADM2, LEG2, LEG3, LEG4, POS4 and STATE_ANSI are lookup tables loaded by the
 * Django template as classic scripts.
 */
import { maplibregl, findFirstLabelLayerId } from "./create_map.js";
import {
  ELECTION_IDS_BY_STATE,
  ELECTION_LABEL_BY_ID,
  PRECINCT_TILE_LAYER_NAME_BY_STATE,
} from "./election_catalog.js";

const OUTLINE_COLOR = "rgba(106,137,204,0.7)";
const PRECINCT_SOURCE_ID = "smaller_combined_precincts";
const PRECINCT_SHADING_LAYER_ID = "precinct-election-shading";
const DEMOGRAPHIC_SHADING_LAYER_ID = "census-demographic-shading";
const UPLOADED_PLAN_ID = "uploaded-district-plan";

const DEMOGRAPHIC_LABEL_BY_CENSUS_COLUMN = {
  whi_alo: "White",
  bla_alo: "Black",
  nat_alo: "American Indian and Alaska Native",
  asi_alo: "Asian",
  pci_alo: "Native Hawaiian or Pacific Islander",
  sor_alo: "Some other race",
  Htot: "Hispanic",
};

const lookupStateAbbreviation = (record) => STATE_ANSI[record.state_code].abbrev;
const legislativeDistrictName = (lookupTable) => (featureId) =>
  `${lookupStateAbbreviation(lookupTable[featureId])} ${lookupTable[featureId].name}`;

function mapboxBoundaryLayer(id, label, sourceLayer, describeFeature) {
  return { id, label, sourceLayer, describeFeature, tilesetUrl: `mapbox://mapbox.boundaries-${id}-v3` };
}

export function listBoundaryLayers(stateAbbreviation, mapboxAccountName) {
  const accountLayer = (id, label, tilesetId, sourceLayer) => ({
    id,
    label,
    sourceLayer,
    tilesetUrl: `mapbox://${mapboxAccountName}.${tilesetId}`,
  });
  const boundaryLayers = [
    mapboxBoundaryLayer("leg2", "Congressional Districts", "boundaries_legislative_2", (id) => legislativeDistrictName(LEG2)(id)),
    mapboxBoundaryLayer("leg3", "State Senate Districts", "boundaries_legislative_3", (id) => legislativeDistrictName(LEG3)(id)),
    mapboxBoundaryLayer("leg4", "State House Districts", "boundaries_legislative_4", (id) => legislativeDistrictName(LEG4)(id)),
    mapboxBoundaryLayer("adm2", "Counties", "boundaries_admin_2", (id) => `${ADM2[id].name} County, ${lookupStateAbbreviation(ADM2[id])}`),
    mapboxBoundaryLayer("pos4", "5-digit Postcode Areas", "boundaries_postal_4", (id) => POS4[id].zipcode),
    mapboxBoundaryLayer("sta5", "2010 Census Block Groups", "boundaries_stats_5"),
    accountLayer("school-districts", "School Districts", "1ezqvmlm", "us_school_districts"),
    accountLayer("tribal-boundaries", "2010 Census Tribal Boundaries", "6jhw01g1", "tl_2020_us_aiannh"),
  ];
  const extraLayersByState = {
    il: [
      accountLayer("chicago-wards", "Chicago Wards", "179v2oeh", "chi_wards"),
      accountLayer("chicago-community-areas", "Chicago Community Areas", "63nswxfc", "chi_comm"),
    ],
    ny: [
      accountLayer("nyc-city-council", "New York City Council districts", "8igk12p1", "nyc_council-08swpg"),
      accountLayer("nyc-state-assembly", "New York City state assembly districts", "61wjirls", "nyc_state_assembly-5gr5zo"),
    ],
    co: [
      accountLayer("commerce-city-wards", "Commerce City Wards", "ccwards", "ccwards"),
      accountLayer("commerce-city-neighborhoods", "Commerce City Neighborhoods", "ccnbh", "ccnbh"),
    ],
  };
  boundaryLayers.push(...(extraLayersByState[stateAbbreviation] ?? []));
  if (stateAbbreviation in PRECINCT_TILE_LAYER_NAME_BY_STATE) {
    boundaryLayers.push(accountLayer(PRECINCT_SOURCE_ID, "Precinct boundaries", "precincts_final", PRECINCT_SOURCE_ID));
  }
  return boundaryLayers;
}

export function listElections(stateAbbreviation) {
  return (ELECTION_IDS_BY_STATE[stateAbbreviation] ?? []).map((id) => ({ id, label: ELECTION_LABEL_BY_ID[id] }));
}

export function listDemographics(stateAbbreviation) {
  return Object.entries(DEMOGRAPHIC_LABEL_BY_CENSUS_COLUMN)
    // New Hampshire census tiles have no Hispanic total
    .filter(([censusColumn]) => !(stateAbbreviation === "nh" && censusColumn === "Htot"))
    .map(([id, label]) => ({ id, label }));
}

/** Adds every reference source and layer, hidden until the visitor switches it on. */
export function addReferenceLayers(map, { stateAbbreviation, mapboxAccountName }) {
  const hidden = { visibility: "none" };
  const censusBlockTilesetName = `${stateAbbreviation}block20`;
  map.addSource(censusBlockTilesetName, { type: "vector", url: `mapbox://${mapboxAccountName}.${censusBlockTilesetName}` });
  map.addLayer(
    {
      id: DEMOGRAPHIC_SHADING_LAYER_ID,
      type: "fill",
      source: censusBlockTilesetName,
      "source-layer": censusBlockTilesetName,
      layout: hidden,
      paint: { "fill-outline-color": "rgb(0,0,0)", "fill-opacity": 0.35 },
    },
    findFirstLabelLayerId(map)
  );

  const hoverPopup = new maplibregl.Popup({ closeButton: false, closeOnClick: false });
  for (const boundaryLayer of listBoundaryLayers(stateAbbreviation, mapboxAccountName)) {
    const { id, sourceLayer, tilesetUrl, describeFeature } = boundaryLayer;
    map.addSource(id, { type: "vector", url: tilesetUrl });
    map.addLayer({
      id: `${id}-lines`,
      type: "line",
      source: id,
      "source-layer": sourceLayer,
      layout: hidden,
      paint: { "line-color": OUTLINE_COLOR, "line-width": 3 },
    });
    if (describeFeature) addHoverHighlight(map, hoverPopup, boundaryLayer);
  }

  if (stateAbbreviation in PRECINCT_TILE_LAYER_NAME_BY_STATE) {
    map.addLayer({
      id: PRECINCT_SHADING_LAYER_ID,
      type: "fill",
      source: PRECINCT_SOURCE_ID,
      "source-layer": PRECINCT_SOURCE_ID,
      layout: hidden,
      paint: { "fill-outline-color": "rgb(0,0,0)", "fill-opacity": 0.35 },
    });
  }
}

/** Highlights the district under the pointer and names it in a popup. */
function addHoverHighlight(map, hoverPopup, { id, sourceLayer, describeFeature }) {
  const fillLayerId = `${id}-fills`;
  let hoveredFeatureId = null;
  const setHovered = (featureId, isHovered) =>
    map.setFeatureState({ source: id, sourceLayer, id: featureId }, { hover: isHovered });
  const clearHover = () => {
    if (hoveredFeatureId !== null) setHovered(hoveredFeatureId, false);
    hoveredFeatureId = null;
    hoverPopup.remove();
  };

  map.addLayer({
    id: fillLayerId,
    type: "fill",
    source: id,
    "source-layer": sourceLayer,
    layout: { visibility: "none" },
    paint: {
      "fill-color": OUTLINE_COLOR,
      "fill-opacity": ["case", ["boolean", ["feature-state", "hover"], false], 0.5, 0],
    },
  });
  map.on("mousemove", fillLayerId, (event) => {
    clearHover();
    hoveredFeatureId = event.features[0].id ?? null;
    if (hoveredFeatureId === null) return;
    setHovered(hoveredFeatureId, true);
    hoverPopup.setLngLat(event.lngLat).setText(describeFeature(hoveredFeatureId)).addTo(map);
  });
  map.on("mouseleave", fillLayerId, clearHover);
}

function setLayerVisible(map, layerId, isVisible) {
  map.setLayoutProperty(layerId, "visibility", isVisible ? "visible" : "none");
}

/** Shows one boundary layer (or none when selectedLayerId is null). */
export function showOnlyBoundaryLayer(map, layerIds, selectedLayerId) {
  for (const layerId of layerIds) {
    const isSelected = layerId === selectedLayerId;
    setLayerVisible(map, `${layerId}-lines`, isSelected);
    if (map.getLayer(`${layerId}-fills`)) setLayerVisible(map, `${layerId}-fills`, isSelected);
  }
}

export function showElectionShading(map, stateAbbreviation, electionId) {
  if (electionId !== null) {
    const democraticVotes = ["to-number", ["get", `${electionId}D`]];
    const republicanVotes = ["to-number", ["get", `${electionId}R`]];
    map.setFilter(PRECINCT_SHADING_LAYER_ID, ["==", ["get", "layer"], PRECINCT_TILE_LAYER_NAME_BY_STATE[stateAbbreviation]]);
    map.setPaintProperty(PRECINCT_SHADING_LAYER_ID, "fill-color", [
      "interpolate-lab", ["linear"],
      ["/", democraticVotes, ["+", democraticVotes, republicanVotes]],
      0, "red", 0.5, "white", 1, "blue",
    ]);
  }
  setLayerVisible(map, PRECINCT_SHADING_LAYER_ID, electionId !== null);
}

export function showDemographicShading(map, censusColumn) {
  if (censusColumn !== null) {
    map.setPaintProperty(DEMOGRAPHIC_SHADING_LAYER_ID, "fill-color", [
      "interpolate-lab", ["linear"],
      // the small constant avoids dividing by zero in unpopulated blocks
      ["/", ["to-number", ["get", censusColumn]], ["+", ["to-number", ["get", "tot"]], 0.01]],
      0, "white", 1, "blue",
    ]);
  }
  setLayerVisible(map, DEMOGRAPHIC_SHADING_LAYER_ID, censusColumn !== null);
}

/** Draws the outline of a GeoJSON file from the visitor's computer, replacing any earlier one. */
export function showUploadedDistrictPlan(map, geojson) {
  if (map.getSource(UPLOADED_PLAN_ID)) {
    map.getSource(UPLOADED_PLAN_ID).setData(geojson);
    return;
  }
  map.addSource(UPLOADED_PLAN_ID, { type: "geojson", data: geojson });
  map.addLayer({
    id: `${UPLOADED_PLAN_ID}-lines`,
    type: "line",
    source: UPLOADED_PLAN_ID,
    paint: { "line-color": OUTLINE_COLOR, "line-width": 3 },
  });
}
