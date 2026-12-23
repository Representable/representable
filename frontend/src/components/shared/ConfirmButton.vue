<script setup>
/* A button that asks "are you sure?" before doing something that cannot be undone. */
import { ref } from "vue";
import { useI18n } from "vue-i18n";
import { VBtn } from "vuetify/components/VBtn";
import { VCard, VCardActions, VCardText, VCardTitle } from "vuetify/components/VCard";
import { VDialog } from "vuetify/components/VDialog";

defineProps({
  label: { type: String, required: true },
  icon: { type: String, default: "" },
  question: { type: String, required: true },
  explanation: { type: String, required: true },
  confirmLabel: { type: String, required: true },
});
const emit = defineEmits(["confirm"]);
const { t } = useI18n();
const isOpen = ref(false);

const confirm = () => {
  isOpen.value = false;
  emit("confirm");
};
</script>

<template>
  <VBtn color="error" variant="outlined" size="small" :aria-label="label" @click="isOpen = true">
    <i v-if="icon" :class="icon"></i>
    <template v-else>{{ label }}</template>
  </VBtn>
  <VDialog v-model="isOpen" max-width="500">
    <VCard>
      <VCardTitle class="text-wrap">{{ question }}</VCardTitle>
      <VCardText>{{ explanation }}</VCardText>
      <VCardActions>
        <VBtn @click="isOpen = false">{{ t("dashboard.cancel") }}</VBtn>
        <VBtn color="error" variant="flat" @click="confirm">{{ confirmLabel }}</VBtn>
      </VCardActions>
    </VCard>
  </VDialog>
</template>
