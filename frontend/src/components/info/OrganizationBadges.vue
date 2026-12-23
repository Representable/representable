<script setup>
/* The states an organization works in. */
defineProps({ states: { type: Array, required: true } });
</script>

<template>
  <p>
    <span v-for="state in states" :key="state" class="v-chip v-chip--density-default v-chip--size-small v-chip--variant-tonal me-1">{{ state }}</span>
  </p>
</template>
