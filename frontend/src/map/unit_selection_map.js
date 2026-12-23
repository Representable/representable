/*
 * The map a community is drawn on: census units from Mapbox tilesets that can
 * be hovered and clicked, and the merged shape of the ones chosen.
 */
import { featureCollection } from "@turf/helpers";
import { union } from "@turf/union";
import { createMapboxStyledMap, createPlaceSearch, maplibregl } from "./create_map.js";

const RENDERED_TIMEOUT_MILLISECONDS = 10000;

/**
 * Where a state's units come from. Source names are also the tileset and layer
 * names, so they must match what is uploaded to Mapbox.
 */
export function unitTypesFor(stateAbbreviation) {
  return {
    BG: { sourceName: `${stateAbbreviation}bg20`, idProperty: "GEOCODE" },
    B: { sourceName: `${stateAbbreviation}block20`, idProperty: stateAbbreviation === "nh" ? "GEOID20" : "GEOCODE" },
  };
}

function boundsOfFeature(feature) {
  const bounds = [Infinity, Infinity, -Infinity, -Infinity];
  const extendWith = (coordinates) => {
    if (typeof coordinates[0] !== "number") return coordinates.forEach(extendWith);
    bounds[0] = Math.min(bounds[0], coordinates[0]);
    bounds[1] = Math.min(bounds[1], coordinates[1]);
    bounds[2] = Math.max(bounds[2], coordinates[0]);
    bounds[3] = Math.max(bounds[3], coordinates[1]);
  };
  extendWith(feature.geometry.coordinates);
  return bounds;
}

export function mergeBounds(boundsList) {
  return boundsList.reduce((merged, bounds) => [
    Math.min(merged[0], bounds[0]),
    Math.min(merged[1], bounds[1]),
    Math.max(merged[2], bounds[2]),
    Math.max(merged[3], bounds[3]),
  ]);
}

/** A feature can arrive in several pieces, one per tile; this makes one unit of each ID. */
function unitsFromFeatures(features, idProperty) {
  const units = new Map();
  for (const feature of features) {
    const id = feature.properties[idProperty];
    const bounds = boundsOfFeature(feature);
    const unit = units.get(id);
    if (unit) unit.bounds = mergeBounds([unit.bounds, bounds]);
    else {
      units.set(id, {
        id,
        bounds,
        population: feature.properties.tot ?? 0,
      });
    }
  }
  return [...units.values()];
}

export function createUnitSelectionMap({ container, accessToken, mapboxUserName, unitTypes, drawLayerName, center, zoom, onUnitsClicked, onReady, getSelectionRadius }) {
  const map = createMapboxStyledMap({
    container,
    accessToken,
    mapboxStyleUrl: "mapbox://styles/mapbox/streets-v12",
    minZoom: 6.5,
    center,
    zoom,
  });
  if (!window.matchMedia("screen and (max-width: 760px)").matches) {
    map.addControl(new maplibregl.NavigationControl({ showCompass: false }));
  }

  let shownUnitType = null;
  let selectedIds = [];
  let hovered = [];
  const layerIds = (unitType) => ["shading", "lines", "highlight"].map((kind) => `${unitTypes[unitType].sourceName}-${kind}`);

  const unitsAt = (point) => {
    const radius = getSelectionRadius();
    const area = [
      [point.x - radius, point.y - radius],
      [point.x + radius, point.y + radius],
    ];
    return map.queryRenderedFeatures(area, { layers: [layerIds(shownUnitType)[0]] });
  };

  const setHovered = (features) => {
    const { sourceName } = unitTypes[shownUnitType];
    for (const [list, hover] of [[hovered, false], [features, true]]) {
      for (const feature of list) {
        if (feature.id !== undefined) map.setFeatureState({ source: sourceName, sourceLayer: sourceName, id: feature.id }, { hover });
      }
    }
    hovered = features;
  };

  const applySelection = () => {
    if (!shownUnitType) return;
    const { idProperty } = unitTypes[shownUnitType];
    map.setFilter(layerIds(shownUnitType)[2], ["in", ["get", idProperty], ["literal", selectedIds]]);
  };

  const showUnitType = (unitType) => {
    if (shownUnitType) setHovered([]);
    for (const type of Object.keys(unitTypes)) {
      for (const layerId of layerIds(type)) map.setLayoutProperty(layerId, "visibility", type === unitType ? "visible" : "none");
    }
    shownUnitType = unitType;
    applySelection();
  };

  const addLayers = () => {
    const firstLabelLayerId = map.getStyle().layers.find((layer) => layer.type === "symbol")?.id;
    for (const { sourceName } of Object.values(unitTypes)) {
      map.addSource(sourceName, { type: "vector", url: `mapbox://${mapboxUserName}.${sourceName}` });
      const layer = { source: sourceName, "source-layer": sourceName };
      map.addLayer({
        ...layer,
        id: `${sourceName}-shading`,
        type: "fill",
        paint: { "fill-color": "#334155", "fill-opacity": ["case", ["boolean", ["feature-state", "hover"], false], 0.2, 0] },
      }, firstLabelLayerId);
      map.addLayer({
        ...layer,
        id: `${sourceName}-lines`,
        type: "line",
        paint: { "line-color": "#475569", "line-width": ["interpolate", ["linear"], ["zoom"], 8, 0.3, 12, 0.8, 15, 1.5], "line-opacity": 0.7 },
      });
      map.addLayer({
        ...layer,
        id: `${sourceName}-highlight`,
        type: "fill",
        paint: { "fill-outline-color": "#0b6e69", "fill-color": "#14a098", "fill-opacity": 0.4 },
        filter: ["boolean", false],
      }, firstLabelLayerId);
    }
    if (drawLayerName) {
      map.addSource(drawLayerName, { type: "vector", url: `mapbox://${mapboxUserName}.${drawLayerName}` });
      map.addLayer({
        id: `${drawLayerName}-lines`,
        type: "line",
        source: drawLayerName,
        "source-layer": drawLayerName,
        paint: { "line-color": "#334155", "line-width": 3, "line-opacity": 0.85 },
      });
    }
  };

  map.once("style.load", () => {
    addLayers();
    map.on("click", (event) => {
      const units = unitsFromFeatures(unitsAt(event.point), unitTypes[shownUnitType].idProperty);
      if (units.length) onUnitsClicked(units);
    });
    if (!window.matchMedia("(pointer: coarse)").matches) {
      map.on("mousemove", (event) => setHovered(unitsAt(event.point)));
      map.on("mouseout", () => setHovered([]));
    }
    onReady();
  });

  const fitToBounds = (bounds, padding) =>
    map.fitBounds(bounds, { duration: 0, padding: Math.min(padding, map.getContainer().clientWidth / 5) });

  /** Resolves once every tile in view has been drawn. */
  const rendered = () =>
    new Promise((resolve, reject) => {
      const timeout = setTimeout(() => reject(new Error("The map took too long to draw")), RENDERED_TIMEOUT_MILLISECONDS);
      map.once("idle", () => {
        clearTimeout(timeout);
        resolve();
      });
      map.triggerRepaint();
    });

  return {
    map,
    showUnitType,
    showSelection(ids) {
      selectedIds = ids;
      applySelection();
    },
    fitToBounds,
    createPlaceSearch(placeholder, onResult) {
      const placeSearch = createPlaceSearch({ accessToken, placeholder, flyTo: { maxZoom: 14 } });
      if (onResult) placeSearch.on("result", onResult);
      const element = placeSearch.onAdd(map);
      // the geocoder only labels itself for Mapbox GL, so MapLibre would ignore clicks on it
      element.classList.add("maplibregl-ctrl");
      return element;
    },
    /** One GeoJSON shape covering the selected units; null if some are not on the map. */
    async mergedShapeOf(selection) {
      const units = Object.values(selection);
      fitToBounds(mergeBounds(units.map((unit) => unit.bounds)), 60);
      await rendered();
      const { idProperty } = unitTypes[shownUnitType];
      const features = map
        .queryRenderedFeatures({ layers: [layerIds(shownUnitType)[0]] })
        .filter((feature) => feature.properties[idProperty] in selection);
      const foundIds = new Set(features.map((feature) => feature.properties[idProperty]));
      if (foundIds.size < units.length) return null;
      const pieces = features.map((feature) => ({ type: "Feature", properties: {}, geometry: feature.geometry }));
      return pieces.length === 1 ? pieces[0].geometry : union(featureCollection(pieces)).geometry;
    },
    remove: () => map.remove(),
  };
}
