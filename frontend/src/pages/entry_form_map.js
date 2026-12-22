/*
 * Gives the not-yet-converted entry form script (geo.js, a classic script) the
 * bundled MapLibre helpers. The template must load geo.js with "defer" after this.
 */
import {
  createMapboxStyledMap,
  createPlaceSearch,
  maplibregl,
  setMapboxStyle,
} from "../map/create_map.js";

Object.assign(window, { maplibregl, createMapboxStyledMap, createPlaceSearch, setMapboxStyle });
