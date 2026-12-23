<script setup>
import { VLayout } from "vuetify/components/VLayout";
import { VSnackbarQueue } from "vuetify/components/VSnackbarQueue";
import { toastQueue } from "../../composables/toast.js";
</script>

<template>
  <!-- a snackbar needs a layout around it, and not every page has one -->
  <VLayout class="toast-layout">
    <VSnackbarQueue v-model="toastQueue" :timeout="4000" closable />
  </VLayout>
</template>

<style>
.toast-layout {
  height: 0;
  min-height: 0;
}
</style>
