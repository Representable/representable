<script setup>
// A group of switches where at most one can be on
defineProps({
  options: { type: Array, required: true },
  selectedId: { type: String, default: null },
  idPrefix: { type: String, required: true },
});
const emit = defineEmits(["select"]);
</script>

<template>
  <div v-for="option in options" :key="option.id" class="switch_box box_1">
    <input
      :id="`${idPrefix}-${option.id}`"
      type="checkbox"
      class="switch_1"
      :checked="selectedId === option.id"
      @change="emit('select', $event.target.checked ? option.id : null)"
    />
    <label :for="`${idPrefix}-${option.id}`">{{ option.label }}</label>
  </div>
</template>
