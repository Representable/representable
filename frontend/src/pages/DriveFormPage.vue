<script setup>
/*
 * Creates a drive (pageData is the organization) or edits one (pageData is the
 * drive). Only governments are offered their own redistricting texts.
 */
import { reactive, ref } from "vue";
import { useI18n } from "vue-i18n";
import { VAlert } from "vuetify/components/VAlert";
import { VBtn } from "vuetify/components/VBtn";
import { VCheckbox } from "vuetify/components/VCheckbox";
import { VSelect } from "vuetify/components/VSelect";
import { VSwitch } from "vuetify/components/VSwitch";
import { VTextarea } from "vuetify/components/VTextarea";
import { VTextField } from "vuetify/components/VTextField";
import { requestJson } from "../api_client.js";
import { useApiForm } from "../composables/api_form.js";

import { showToastOnNextPage } from "../composables/toast.js";

const props = defineProps({ pageData: { type: Object, required: true } });
const { t } = useI18n();
const { isSending, fieldErrors, generalError, submit } = useApiForm();

const drive = props.pageData.organization ? props.pageData : null;
const organization = drive ? drive.organization : props.pageData;
const isBlockedByEmail = !drive && !organization.is_email_verified;
const customFields = [
  { name: "opt_redist_title", limit: 100 },
  { name: "opt_redist_info", limit: 700 },
  { name: "opt_criteria_title", limit: 100 },
  { name: "opt_criteria_info", limit: 700 },
  { name: "opt_coi_def_title", limit: 100 },
  { name: "opt_coi_def_info", limit: 700 },
];
const fields = reactive({
  name: drive?.name ?? "",
  description: drive?.description ?? "",
  state: drive?.state ?? (organization.states.length === 1 ? organization.states[0] : null),
  require_user_addresses: drive ? drive.require_user_addresses : true,
  // the model's default is not one of the choices; anything but census blocks means block groups
  units: drive?.units === "B" ? "B" : "BG",
  ...Object.fromEntries(customFields.map(({ name }) => [name, drive?.[name] ?? ""])),
});
const showsCustomFields = ref(customFields.some(({ name }) => fields[name]));
// "statesDatabase" is a global from states.js
const stateOptions = organization.states.map((code) => ({ value: code, title: statesDatabase[code] }));

const save = async () => {
  let savedDrive;
  const saved = await submit(async () => {
    savedDrive = await requestJson(drive ? drive.api_url : `${organization.api_url}drives/`, {
      method: drive ? "PATCH" : "POST",
      body: fields,
    });
  });
  if (!saved) return;
  showToastOnNextPage(t(drive ? "toast.changes_saved" : "toast.drive_created"));
  window.location.href = savedDrive.manage_url;
};
</script>

<template>
  <div class="v-container dashboard-page">
    <p><a :href="organization.home_url"><i class="fa fa-chevron-left"></i> {{ organization.name }}</a></p>
    <div v-if="isBlockedByEmail" class="text-center">
      <h5>{{ t("dashboard.create_a_drive") }}</h5>
      <p>{{ t("dashboard.verify_email_first") }}</p>
    </div>
    <div v-else class="v-row">
      <form class="v-col v-col--cols-12 v-col--cols-md-7" @submit.prevent="save">
        <h3 class="mb-2">{{ drive ? t("dashboard.update_drive") : t("dashboard.create_a_drive") }}</h3>
        <p v-if="!drive">{{ t("dashboard.create_drive_introduction") }}</p>
        <VTextField v-model="fields.name" :label="t('dashboard.drive_title')" maxlength="128" required :error-messages="fieldErrors.name" />
        <VSelect v-model="fields.state" :items="stateOptions" :label="t('dashboard.state')" :error-messages="fieldErrors.state" />
        <VTextarea v-model="fields.description" :label="t('dashboard.description')" maxlength="700" required :error-messages="fieldErrors.description" />
        <VSelect v-model="fields.units" :items="pageData.unit_choices" :label="t('dashboard.mapping_units')" :error-messages="fieldErrors.units" />
        <VCheckbox v-model="fields.require_user_addresses" :label="t('dashboard.require_addresses')" />
        <template v-if="organization.government">
          <VSwitch v-model="showsCustomFields" color="brand" :label="t('dashboard.edit_redistricting_information')" />
          <template v-if="showsCustomFields">
            <component
              :is="field.limit > 100 ? VTextarea : VTextField"
              v-for="field in customFields"
              :key="field.name"
              v-model="fields[field.name]"
              :label="t(`dashboard.${field.name}`)"
              :maxlength="field.limit"
              :error-messages="fieldErrors[field.name]"
            />
          </template>
        </template>
        <p v-if="!drive">
          {{ t("dashboard.custom_question_request") }} <a href="mailto:team@representable.org">team@representable.org</a>.
        </p>
        <VAlert v-if="generalError" type="error" class="mb-4">{{ generalError }}</VAlert>
        <VBtn type="submit" color="brand" :loading="isSending">{{ t("dashboard.submit") }}</VBtn>
      </form>
      <aside v-if="!drive" class="v-col v-col--cols-12 v-col--cols-md-5">
        <h5>{{ t("dashboard.landing_page") }}</h5>
        <p>{{ t("dashboard.landing_page_explanation") }}</p>
        <img width="100%" src="/static/img/drive_preview.png" :alt="t('dashboard.landing_page')" class="elevation-6" />
      </aside>
    </div>
  </div>
</template>
