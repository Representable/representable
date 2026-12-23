/*
 * Layers drawn under the communities for context: political boundaries,
 * precinct election results, census demographics, and uploaded district plans.
 * ADM2, LEG2, LEG3, LEG4, POS4 and STATE_ANSI are lookup tables loaded by the
 * Django template as classic scripts.
 */
import { i18n } from "../i18n/index.js";
import { maplibregl, findFirstLabelLayerId } from "./create_map.js";
import "./data_tooltip.css";
import {
  ELECTION_IDS_BY_STATE,
  ELECTION_LABEL_BY_ID,
  PRECINCT_TILE_LAYER_NAME_BY_STATE,
} from "./election_catalog.js";

// dark and neutral, so district lines read over both choropleths
const BOUNDARY_COLOR = "#334155";
const UPLOADED_PLAN_COLOR = "#d9480f";
const BOUNDARY_LINE_PAINT = {
  "line-color": BOUNDARY_COLOR,
  "line-width": ["interpolate", ["linear"], ["zoom"], 4, 0.6, 8, 1.4, 12, 2.5],
  "line-opacity": 0.85,
};
// borders between blocks or precincts only appear once zoomed in; from further out they hide the shading
export const CHOROPLETH_OPACITY = 0.72;
// [share of population, color]; closer steps at the low end, where most groups' shares fall
export const DEMOGRAPHIC_RAMP = [
  [0, "#f5f3fa"], [0.05, "#e0dcef"], [0.15, "#c3bedf"], [0.3, "#a29bca"], [0.55, "#7a68ae"], [1, "#3f1680"],
];
// [Democratic share of the two-party vote, color], colorblind-safe red to blue
export const ELECTION_RAMP = [
  [0.2, "#b2182b"], [0.35, "#e0705a"], [0.45, "#f7b799"], [0.5, "#f7f7f7"],
  [0.55, "#a7cfe4"], [0.65, "#4f9bc7"], [0.8, "#2166ac"],
];
const CHOROPLETH_PAINT = {
  "fill-outline-color": ["interpolate", ["linear"], ["zoom"], 9, "rgba(255,255,255,0)", 12, "rgba(255,255,255,0.7)"],
  "fill-opacity": CHOROPLETH_OPACITY,
};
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
export function addReferenceLayers(map, { stateAbbreviation, mapboxAccountName, selection }) {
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
      paint: CHOROPLETH_PAINT,
    },
    findFirstLabelLayerId(map)
  );

  const boundaryLayers = listBoundaryLayers(stateAbbreviation, mapboxAccountName);
  for (const boundaryLayer of boundaryLayers) {
    const { id, sourceLayer, tilesetUrl, describeFeature } = boundaryLayer;
    map.addSource(id, { type: "vector", url: tilesetUrl });
    map.addLayer({
      id: `${id}-lines`,
      type: "line",
      source: id,
      "source-layer": sourceLayer,
      layout: hidden,
      paint: BOUNDARY_LINE_PAINT,
    }, findFirstLabelLayerId(map));
    if (describeFeature) addHoverHighlight(map, boundaryLayer);
  }

  if (stateAbbreviation in PRECINCT_TILE_LAYER_NAME_BY_STATE) {
    map.addLayer(
      {
        id: PRECINCT_SHADING_LAYER_ID,
        type: "fill",
        source: PRECINCT_SOURCE_ID,
        "source-layer": PRECINCT_SOURCE_ID,
        layout: hidden,
        paint: CHOROPLETH_PAINT,
      },
      // under every district line
      `${boundaryLayers[0].id}-lines`
    );
  }

  addDataTooltip(map, { stateAbbreviation, boundaryLayers, selection });
}

/** Adds a child element; textContent keeps tile data from being read as HTML. */
function append(parent, tagName, text = "") {
  const element = parent.appendChild(document.createElement(tagName));
  element.textContent = text;
  return element;
}

/**
 * One popup for everything switched on under the pointer: the district's name,
 * then the numbers behind each choropleth. Tapping shows it on touch screens.
 */
function addDataTooltip(map, { stateAbbreviation, boundaryLayers, selection }) {
  const popup = new maplibregl.Popup({
    closeButton: false,
    closeOnClick: false,
    offset: 14,
    className: "data-tooltip",
  });
  const demographics = listDemographics(stateAbbreviation);
  const elections = listElections(stateAbbreviation);
  const { t, locale } = i18n.global;
  const count = (value) => value.toLocaleString(locale.value);
  const percent = (value) => value.toLocaleString(locale.value, { style: "percent", maximumFractionDigits: 1 });

  function rowsAt(point) {
    const featureIn = (layerId) =>
      map.getLayer(layerId) ? map.queryRenderedFeatures(point, { layers: [layerId] })[0] : undefined;
    const rows = [];

    const boundaryLayer = boundaryLayers.find((layer) => layer.id === selection.boundaryLayerId);
    const district = boundaryLayer?.describeFeature && featureIn(`${boundaryLayer.id}-fills`);
    if (district?.id !== undefined) rows.push({ title: boundaryLayer.describeFeature(district.id) });

    const block = selection.demographicId !== null && featureIn(DEMOGRAPHIC_SHADING_LAYER_ID);
    if (block) {
      const total = Number(block.properties.tot);
      const group = Number(block.properties[selection.demographicId]);
      rows.push({
        title: demographics.find((option) => option.id === selection.demographicId).label,
        ...(total > 0
          ? {
              value: percent(group / total),
              caption: `${count(group)} / ${count(total)}`,
              bar: [{ share: group / total, color: DEMOGRAPHIC_RAMP.at(-1)[1] }],
            }
          : { caption: t("tooltip_no_population") }),
      });
    }

    const precinct = selection.electionId !== null && featureIn(PRECINCT_SHADING_LAYER_ID);
    if (precinct) {
      const democratic = Number(precinct.properties[`${selection.electionId}D`]);
      const republican = Number(precinct.properties[`${selection.electionId}R`]);
      const total = democratic + republican;
      const parties = [
        { label: t("legend_democratic"), votes: democratic, color: ELECTION_RAMP.at(-1)[1] },
        { label: t("legend_republican"), votes: republican, color: ELECTION_RAMP[0][1] },
      ].map((party) => ({ ...party, share: party.votes / total }));
      rows.push({
        title: elections.find((option) => option.id === selection.electionId).label,
        ...(total > 0 ? { parties, bar: parties } : { caption: t("tooltip_no_votes") }),
      });
    }
    return rows;
  }

  function show({ point, lngLat }) {
    const rows = rowsAt(point);
    if (!rows.length) return popup.remove();

    const content = document.createElement("div");
    for (const { title, value, caption, bar, parties } of rows) {
      const section = append(content, "section");
      append(section, "h6", title);
      if (value) append(section, "span", value).className = "data-tooltip-value";
      if (caption) append(section, "span", caption).className = "data-tooltip-caption";
      if (bar) {
        const track = append(section, "div");
        track.className = "data-tooltip-bar";
        for (const { share, color } of bar) {
          Object.assign(append(track, "span").style, { width: `${share * 100}%`, background: color });
        }
      }
      for (const party of parties ?? []) {
        const line = append(section, "div");
        line.className = "data-tooltip-party";
        append(line, "i").style.background = party.color;
        append(line, "span", party.label);
        append(line, "b", percent(party.share));
        append(line, "small", count(party.votes));
      }
    }
    popup.setLngLat(lngLat).setDOMContent(content);
    if (!popup.isOpen()) popup.addTo(map);
  }

  map.on("mousemove", show);
  map.on("click", show);
  map.on("mouseout", () => popup.remove());
}

/** Highlights the district under the pointer. */
function addHoverHighlight(map, { id, sourceLayer }) {
  const fillLayerId = `${id}-fills`;
  let hoveredFeatureId = null;
  const setHovered = (featureId, isHovered) =>
    map.setFeatureState({ source: id, sourceLayer, id: featureId }, { hover: isHovered });
  const clearHover = () => {
    if (hoveredFeatureId !== null) setHovered(hoveredFeatureId, false);
    hoveredFeatureId = null;
  };

  map.addLayer({
    id: fillLayerId,
    type: "fill",
    source: id,
    "source-layer": sourceLayer,
    layout: { visibility: "none" },
    paint: {
      "fill-color": BOUNDARY_COLOR,
      "fill-opacity": ["case", ["boolean", ["feature-state", "hover"], false], 0.2, 0],
    },
  }, findFirstLabelLayerId(map));
  map.on("mousemove", fillLayerId, (event) => {
    clearHover();
    hoveredFeatureId = event.features[0].id ?? null;
    if (hoveredFeatureId === null) return;
    setHovered(hoveredFeatureId, true);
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
      "case",
      ["==", ["+", democraticVotes, republicanVotes], 0], "rgba(0,0,0,0)",
      [
        "interpolate-lab", ["linear"],
        ["/", democraticVotes, ["+", democraticVotes, republicanVotes]],
        ...ELECTION_RAMP.flat(),
      ],
    ]);
  }
  setLayerVisible(map, PRECINCT_SHADING_LAYER_ID, electionId !== null);
}

export function showDemographicShading(map, censusColumn) {
  if (censusColumn !== null) {
    map.setPaintProperty(DEMOGRAPHIC_SHADING_LAYER_ID, "fill-color", [
      "case",
      // leave unpopulated blocks unshaded
      ["==", ["to-number", ["get", "tot"]], 0], "rgba(0,0,0,0)",
      [
        "interpolate-lab", ["linear"],
        ["/", ["to-number", ["get", censusColumn]], ["to-number", ["get", "tot"]]],
        ...DEMOGRAPHIC_RAMP.flat(),
      ],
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
    paint: { "line-color": UPLOADED_PLAN_COLOR, "line-width": 2.5 },
  });
}
