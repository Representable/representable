<script setup>
/* Color keys for whichever choropleths are switched on. */
import { computed } from "vue";
import { useI18n } from "vue-i18n";
import { VSheet } from "vuetify/components/VSheet";
import { CHOROPLETH_OPACITY, DEMOGRAPHIC_RAMP, ELECTION_RAMP } from "../../map/reference_layers.js";

const props = defineProps({ referenceLayers: { type: Object, required: true } });
const { t } = useI18n();

/** A gradient with each color placed at its value between the ramp's two ends. */
function gradientOf(ramp) {
  const [lowest] = ramp[0];
  const [highest] = ramp[ramp.length - 1];
  const stops = ramp.map(([value, color]) => `${color} ${((value - lowest) / (highest - lowest)) * 100}%`);
  return `linear-gradient(to right, ${stops.join(", ")})`;
}

const legends = computed(() => {
  const { selection, demographics, elections } = props.referenceLayers;
  const labelOf = (options, id) => options.find((option) => option.id === id)?.label;
  const shown = [];
  if (selection.demographicId !== null) {
    shown.push({
      id: "demographic",
      title: `${labelOf(demographics, selection.demographicId)}: ${t("legend_population_share")}`,
      gradient: gradientOf(DEMOGRAPHIC_RAMP),
      ticks: ["0%", "50%", "100%"],
    });
  }
  if (selection.electionId !== null) {
    shown.push({
      id: "election",
      title: `${labelOf(elections, selection.electionId)}: ${t("legend_vote_share")}`,
      gradient: gradientOf(ELECTION_RAMP),
      // the colors stop changing at 80% for either party
      ticks: [`${t("legend_republican")} 80%+`, "50%", `${t("legend_democratic")} 80%+`],
    });
  }
  return shown;
});
</script>

<template>
  <VSheet v-if="legends.length" class="map-legend pa-3" rounded="lg" elevation="2">
    <div v-for="legend in legends" :key="legend.id" class="map-legend-entry">
      <div class="text-caption font-weight-bold">{{ legend.title }}</div>
      <!-- the scale runs left to right in every language, like the map's numbers -->
      <div dir="ltr">
        <div class="map-legend-bar" :style="{ background: legend.gradient, opacity: CHOROPLETH_OPACITY }"></div>
        <div class="d-flex justify-space-between text-caption">
          <span v-for="tick in legend.ticks" :key="tick">{{ tick }}</span>
        </div>
      </div>
    </div>
  </VSheet>
</template>

<style>
.map-legend {
  position: absolute;
  left: 1rem;
  bottom: 2rem;
  z-index: 1;
  width: 17rem;
  max-width: calc(100% - 2rem);
}

.map-legend-entry + .map-legend-entry {
  margin-top: 0.5rem;
}

.map-legend-bar {
  height: 0.75rem;
  border-radius: 2px;
}
</style>
