<script setup>
import { useI18n } from "vue-i18n";
import { VExpansionPanel, VExpansionPanels } from "vuetify/components/VExpansionPanel";
import { VSelect } from "vuetify/components/VSelect";
import { VTextField } from "vuetify/components/VTextField";

defineProps({
  answers: { type: Object, required: true },
  errors: { type: Object, required: true },
  isAddressRequired: { type: Boolean, required: true },
});

const { t } = useI18n();
// "statesDatabase" is a global from states.js
const stateOptions = Object.entries(statesDatabase).map(([value, title]) => ({ value, title }));
const addressFields = [
  { name: "street", label: "entry.street", autocomplete: "street-address", maxlength: 500 },
  { name: "city", label: "entry.city", autocomplete: "address-level2", maxlength: 100 },
  { name: "state", label: "entry.address_state", options: stateOptions },
  { name: "zipcode", label: "entry.zipcode", autocomplete: "postal-code", maxlength: 12 },
];
</script>

<template>
  <section>
    <p class="text-center text-medium-emphasis">{{ t("entry.step_1") }}</p>
    <h2 class="text-center mb-6">{{ t("entry.about_you") }}</h2>
    <VTextField
      v-model="answers.user_name"
      :label="`${t('entry.full_name')} *`"
      autocomplete="name"
      maxlength="500"
      :error-messages="errors.user_name"
    />
    <p v-if="errors.address" class="text-error mb-2" role="alert">{{ errors.address }}</p>
    <component
      :is="field.options ? VSelect : VTextField"
      v-for="field in addressFields"
      :key="field.name"
      v-model="answers.address[field.name]"
      :items="field.options"
      :label="isAddressRequired ? `${t(field.label)} *` : t(field.label)"
      :autocomplete="field.autocomplete"
      :maxlength="field.maxlength"
      :error="Boolean(errors.address) && !answers.address[field.name].trim()"
    />
    <VExpansionPanels variant="accordion" flat>
      <VExpansionPanel :title="t('entry.why_information')">
        <template #text><p v-html="t('entry.privacy_explanation')"></p></template>
      </VExpansionPanel>
    </VExpansionPanels>
  </section>
</template>
