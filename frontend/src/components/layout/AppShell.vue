<script setup>
/* Vuetify's root, for a page body that sits between Django's navbar and footer. */
import { VApp } from "vuetify/components/VApp";
</script>

<template>
  <VApp class="app-page">
    <slot />
  </VApp>
</template>

<style>
/* VApp is meant for a whole page */
.app-page > .v-application__wrap {
  min-height: 0;
}

.app-page .v-card-title {
  white-space: normal;
}

.app-page .v-expansion-panel-title__icon .v-icon {
  font-size: 1rem;
}

.app-page .user-text {
  white-space: pre-line;
  overflow-wrap: anywhere;
}
</style>
