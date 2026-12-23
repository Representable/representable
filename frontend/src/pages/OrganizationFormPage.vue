<script setup>
/* Creates an organization, or edits one when given an existing one. */
import { computed, reactive, ref } from "vue";
import { useI18n } from "vue-i18n";
import { VAlert } from "vuetify/components/VAlert";
import { VBtn } from "vuetify/components/VBtn";
import { VCheckbox } from "vuetify/components/VCheckbox";
import { VFileInput } from "vuetify/components/VFileInput";
import { VSelect } from "vuetify/components/VSelect";
import { VTextarea } from "vuetify/components/VTextarea";
import { VTextField } from "vuetify/components/VTextField";
import { requestJson } from "../api_client.js";
import { useApiForm } from "../composables/api_form.js";

import { showToastOnNextPage } from "../composables/toast.js";

const props = defineProps({ pageData: { type: Object, required: true } });
const { t } = useI18n();
const { isSending, fieldErrors, generalError, submit } = useApiForm();

const isNew = Boolean(props.pageData.create_url);
const fields = reactive({
  name: props.pageData.name ?? "",
  description: props.pageData.description ?? "",
  ext_link: props.pageData.ext_link ?? "",
  state: null,
  government: false,
});
const logoFile = ref(null);
const logoPreview = computed(() =>
  logoFile.value ? URL.createObjectURL(logoFile.value) : (props.pageData.logo ?? "/static/img/upload_photo.png"),
);
// "states" and "statesDatabase" are globals from states.js
const stateOptions = states.map((code) => ({ value: code.toUpperCase(), title: statesDatabase[code.toUpperCase()] }));

const save = async () => {
  const body = new FormData();
  body.append("name", fields.name);
  body.append("description", fields.description);
  body.append("ext_link", fields.ext_link);
  if (isNew) {
    if (fields.state) body.append("states", fields.state);
    body.append("government", fields.government);
  }
  if (logoFile.value) body.append("logo", logoFile.value);

  let organization;
  const saved = await submit(async () => {
    organization = await requestJson(props.pageData.create_url ?? props.pageData.api_url, {
      method: isNew ? "POST" : "PATCH",
      body,
    });
  });
  if (!saved) return;
  showToastOnNextPage(t(isNew ? "toast.organization_created" : "toast.changes_saved"));
  window.location.href = organization.home_url;
};
</script>

<template>
  <form class="v-container dashboard-page dashboard-form" @submit.prevent="save">
    <h5 class="text-center">{{ isNew ? t("dashboard.create_an_organization") : t("dashboard.edit_organization") }}</h5>
    <div class="text-center my-4">
      <img :src="logoPreview" :alt="t('dashboard.logo')" width="150" />
    </div>
    <VFileInput v-model="logoFile" accept="image/*" :label="t('dashboard.logo')" :error-messages="fieldErrors.logo" />
    <VTextField v-model="fields.name" :label="t('dashboard.organization_name')" maxlength="128" required :error-messages="fieldErrors.name" />
    <VTextarea v-model="fields.description" :label="t('dashboard.description')" maxlength="500" rows="4" :error-messages="fieldErrors.description" />
    <VTextField v-model="fields.ext_link" type="url" :label="t('dashboard.website')" maxlength="200" :error-messages="fieldErrors.ext_link" />
    <template v-if="isNew">
      <VSelect v-model="fields.state" :items="stateOptions" :label="t('dashboard.state')" :error-messages="fieldErrors.states" />
      <VCheckbox v-model="fields.government" :label="t('dashboard.is_government')" />
    </template>
    <VAlert v-if="generalError" type="error" class="mb-4">{{ generalError }}</VAlert>
    <div class="text-center">
      <VBtn type="submit" color="brand" :loading="isSending">{{ t("dashboard.submit") }}</VBtn>
    </div>
  </form>
</template>
