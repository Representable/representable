import * as maplibregl from "maplibre-gl";
import maplibreWorkerUrl from "maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url";
import MapboxGeocoder from "@mapbox/mapbox-gl-geocoder";
import {
  isMapboxURL,
  transformMapboxStyle,
  transformMapboxUrl,
} from "maplibregl-mapbox-request-transformer";
import "maplibre-gl/dist/maplibre-gl.css";
import "@mapbox/mapbox-gl-geocoder/dist/mapbox-gl-geocoder.css";

maplibregl.setWorkerUrl(maplibreWorkerUrl);

export { maplibregl };

const CENTER_OF_UNITED_STATES = [-96.7026, 40.8136];

// The newest classic Mapbox styles. Mapbox Standard only renders in Mapbox GL JS, not MapLibre.
export const LIGHT_BASEMAP_URL = "mapbox://styles/mapbox/light-v11";

export const COMMUNITY_FILL_COLOR = "#14a098";
export const COMMUNITY_OUTLINE_COLOR = "#0b6e69";

/** Creates a MapLibre map that renders a style hosted on Mapbox. */
export function createMapboxStyledMap({ container, mapboxStyleUrl, accessToken, ...mapOptions }) {
  if (!accessToken) throw new Error("A Mapbox access token is required to load map tiles");

  const map = new maplibregl.Map({
    container,
    center: CENTER_OF_UNITED_STATES,
    zoom: 3,
    transformRequest: (url, resourceType) =>
      isMapboxURL(url) ? transformMapboxUrl(url, resourceType, accessToken) : { url },
    ...mapOptions,
  });
  setMapboxStyle(map, mapboxStyleUrl);
  return map;
}

export function setMapboxStyle(map, mapboxStyleUrl) {
  map.setStyle(mapboxStyleUrl, { transformStyle: transformMapboxStyle });
}

export function createPlaceSearch({ accessToken, ...geocoderOptions }) {
  return new MapboxGeocoder({
    accessToken,
    mapboxgl: maplibregl,
    countries: "us",
    ...geocoderOptions,
  });
}

/** Search box, "find my location", and (on larger screens) zoom buttons. */
export function addStandardMapControls(map, accessToken) {
  const placeSearch = createPlaceSearch({ accessToken });
  map.addControl(placeSearch, "top-right");
  // The geocoder only labels itself for Mapbox GL, so MapLibre would ignore clicks on it
  placeSearch.container.classList.add("maplibregl-ctrl");

  map.addControl(
    new maplibregl.GeolocateControl({
      positionOptions: { enableHighAccuracy: true },
      trackUserLocation: true,
    })
  );
  if (!window.matchMedia("screen and (max-width: 760px)").matches) {
    map.addControl(new maplibregl.NavigationControl({ showCompass: false }));
  }
}

export function findFirstLabelLayerId(map) {
  return map.getStyle().layers.find((layer) => layer.type === "symbol")?.id;
}

export function boundsOfGeometry(geometry) {
  const bounds = new maplibregl.LngLatBounds();
  const extendWith = (coordinates) => {
    if (typeof coordinates[0] === "number") bounds.extend(coordinates);
    else coordinates.forEach(extendWith);
  };
  extendWith(geometry.coordinates);
  return bounds;
}

/** Reads the data Django embedded with the json_script template filter. */
export function readPageData(elementId) {
  return JSON.parse(document.getElementById(elementId).textContent);
}
