<script setup>
import { useI18n } from "vue-i18n";
import { VBtn } from "vuetify/components/VBtn";
import { VCard, VCardActions, VCardText, VCardTitle } from "vuetify/components/VCard";
import { VDialog } from "vuetify/components/VDialog";

const isOpen = defineModel({ type: Boolean, required: true });
const { t } = useI18n();
const questions = [
  { question: "entry.what_are_units", answer: "entry.units_answer" },
  { question: "entry.why_unable_to_save", answer: "entry.must_be_contiguous" },
  { question: "entry.map_outside_state", answer: "entry.map_outside_state_answer" },
  { question: "entry.how_large", answer: "entry.how_large_answer" },
];
</script>

<template>
  <VDialog v-model="isOpen" max-width="640" scrollable>
    <VCard>
      <VCardTitle>{{ t("entry.how_to_draw") }}</VCardTitle>
      <VCardText>
        <p class="mb-3">{{ t("entry.how_to_draw_text") }}</p>
        <iframe class="help-video mb-4" src="https://www.youtube.com/embed/VPYXjOs9qAg" :title="t('entry.how_to_draw')" allowfullscreen></iframe>
        <h3 class="mb-2">{{ t("entry.faq") }}</h3>
        <template v-for="item in questions" :key="item.question">
          <h4>{{ t(item.question) }}</h4>
          <p class="mb-3" v-html="t(item.answer)"></p>
        </template>
      </VCardText>
      <VCardActions class="justify-end"><VBtn @click="isOpen = false">{{ t("entry.close") }}</VBtn></VCardActions>
    </VCard>
  </VDialog>
</template>

<style scoped>
.help-video { width: 100%; aspect-ratio: 16 / 9; border: 0; }
</style>
