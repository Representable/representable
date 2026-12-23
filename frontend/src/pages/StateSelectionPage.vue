<script setup>
/* Pick a state, from a list or a clickable map, to add to it or to view its maps. */
import { ref } from "vue";
import { useI18n } from "vue-i18n";
import { usaMap } from "../map/us_map_paths.js";

const { t } = useI18n();

// "states" and "statesDatabase" are globals from states.js
const supportedStates = states.map((code) => ({ code, name: statesDatabase[code.toUpperCase()] }));
const supportedCodes = new Set(states);
const destination = window.location.pathname.includes("map") ? "/map/" : "/state/";
const selectedCode = ref("");

const openState = (code) => {
  window.location.href = destination + code;
};
</script>

<template>
  <div class="mb-12 mt-4">
    <div class="text-center">
      <h2 class="my-4 font-weight-light d-none d-sm-block">{{ t("state_selection.select_your_state") }}</h2>
      <h4 class="my-4 font-weight-light d-sm-none">{{ t("state_selection.select_your_state") }}</h4>
      <label for="stateSelectionDropdown" class="d-sr-only">Select a state:</label>
      <select id="stateSelectionDropdown" v-model="selectedCode" class="state-select light-blue-bg px-4 border-0 py-2 rounded" @change="openState(selectedCode)">
        <option label="" value=""></option>
        <option v-for="state in supportedStates" :key="state.code" :value="state.code">{{ state.name }}</option>
      </select>
    </div>
    <div id="usa-map">
      <svg :viewBox="`0 0 ${usaMap.width} ${usaMap.height}`" class="usa-map-svg">
        <template v-for="(shape, code) in usaMap.paths" :key="code">
          <path
            v-if="supportedCodes.has(code)"
            :d="shape.path"
            class="usa-map-state is-supported"
            tabindex="0"
            role="link"
            @click="openState(code)"
            @keydown.enter="openState(code)"
            @mouseenter="selectedCode = code"
          >
            <title>{{ shape.name }}</title>
          </path>
          <path v-else :d="shape.path" class="usa-map-state" />
        </template>
      </svg>
    </div>
  </div>
</template>
