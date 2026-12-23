<script setup>
// A group of switches where at most one can be on
import { VSwitch } from "vuetify/components/VSwitch";

defineProps({
  options: { type: Array, required: true },
  selectedId: { type: String, default: null },
});
const emit = defineEmits(["select"]);
</script>

<template>
  <VSwitch
    v-for="option in options"
    :key="option.id"
    :label="option.label"
    :model-value="selectedId === option.id"
    color="brand"
    density="compact"
    hide-details
    @update:model-value="emit('select', $event ? option.id : null)"
  />
</template>
