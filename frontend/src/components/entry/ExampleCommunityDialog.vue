<script setup>
import { ref } from "vue";
import { useI18n } from "vue-i18n";
import { VBtn } from "vuetify/components/VBtn";
import { VCard, VCardText, VCardActions } from "vuetify/components/VCard";
import { VDialog } from "vuetify/components/VDialog";

const { t } = useI18n();
const isOpen = ref(false);
const sections = [
  { title: "entry.activities", text: "entry.example_activities" },
  { title: "entry.cultural", text: "entry.example_cultural" },
  { title: "entry.economic", text: "entry.example_economic" },
  { title: "entry.needs", text: "entry.example_needs" },
];
</script>

<template>
  <VBtn variant="outlined" color="brand" rounded="pill" @click="isOpen = true">{{ t("entry.example_community") }}</VBtn>
  <VDialog v-model="isOpen" max-width="800" scrollable>
    <VCard>
      <VCardText>
        <div class="d-flex align-center ga-4 mb-4">
          <img src="/static/img/example-comm-face.jpg" alt="" class="example-face" />
          <p>{{ t("entry.example_intro") }}</p>
        </div>
        <h3>{{ t("entry.example_name") }}</h3>
        <p class="text-medium-emphasis mb-3">{{ t("entry.example_organization") }}</p>
        <img src="/static/img/example-comm.png" alt="" class="example-map mb-4" />
        <template v-for="section in sections" :key="section.title">
          <h4>{{ t(section.title) }}</h4>
          <p class="mb-4">{{ t(section.text) }}</p>
        </template>
      </VCardText>
      <VCardActions class="justify-end"><VBtn @click="isOpen = false">{{ t("entry.close") }}</VBtn></VCardActions>
    </VCard>
  </VDialog>
</template>

<style scoped>
.example-face { width: 72px; height: 72px; border-radius: 50%; object-fit: cover; }
.example-map { display: block; max-width: 100%; }
</style>
