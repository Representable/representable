<script setup>
/* An organization's admin home: its details, drives and first steps. */
import { useI18n } from "vue-i18n";
import { VBtn } from "vuetify/components/VBtn";
import { requestJson } from "../api_client.js";
import ConfirmButton from "../components/shared/ConfirmButton.vue";
import OrganizationBadges from "../components/info/OrganizationBadges.vue";

import { showToastOnNextPage } from "../composables/toast.js";

const props = defineProps({ pageData: { type: Object, required: true } });
const { t } = useI18n();
const organization = props.pageData;
const mapAddress = new URL(organization.map_url, window.location.origin).href;

const deleteOrganization = async () => {
  await requestJson(organization.api_url, { method: "DELETE" });
  showToastOnNextPage(t("toast.organization_deleted"));
  window.location.href = "/dashboard/";
};
</script>

<template>
  <div class="v-container dashboard-page">
    <div class="d-flex justify-space-between align-center">
      <h5>
        {{ organization.name }}
        <img v-if="organization.verified" class="verified-logo" src="/static/img/verified.svg" alt="verified check mark" />
      </h5>
      <ConfirmButton
        :label="t('dashboard.delete_organization')"
        icon="fa fa-trash"
        :question="t('dashboard.delete_organization_question')"
        :explanation="t('dashboard.delete_organization_explanation')"
        :confirm-label="t('dashboard.delete_organization_confirm')"
        @confirm="deleteOrganization"
      />
    </div>
    <OrganizationBadges :states="organization.states" />
    <p><strong>{{ t("dashboard.description") }}:</strong> {{ organization.description }}</p>
    <div class="d-flex flex-wrap ga-2">
      <VBtn variant="outlined" color="brand" :href="organization.edit_url">{{ t("dashboard.edit_details") }}</VBtn>
      <VBtn variant="outlined" color="brand" :href="organization.members_url">{{ t("dashboard.add_admins") }}</VBtn>
    </div>

    <h5 class="mt-8">{{ t("dashboard.community_mapping_drives") }}</h5>
    <ul v-if="organization.drives.length" class="pl-6">
      <li v-for="drive in organization.drives" :key="drive.id" class="my-2">
        <span>{{ drive.name }}</span>
        <VBtn class="ms-3" color="brand" size="small" :href="drive.manage_url">{{ t("dashboard.manage") }}</VBtn>
      </li>
    </ul>
    <p v-else>{{ t("dashboard.no_drives") }}</p>
    <VBtn color="brand" :href="organization.create_drive_url">{{ t("dashboard.create_new") }}</VBtn>

    <div class="v-row mt-8">
      <div class="v-col v-col--cols-12 v-col--cols-md-4">
        <h6><strong>{{ t("dashboard.step_toolkit") }}</strong></h6>
        <p>{{ t("dashboard.step_toolkit_text") }}</p>
        <VBtn variant="outlined" color="brand" target="_blank" href="https://drive.google.com/file/d/1NHkU_SazAHgF2rv7-9we13rsBonv8s5S/view?usp=sharing">
          {{ t("dashboard.view_and_download") }}
        </VBtn>
      </div>
      <div class="v-col v-col--cols-12 v-col--cols-md-4">
        <h6><strong>{{ t("dashboard.step_drive") }}</strong></h6>
        <p>{{ t("dashboard.step_drive_text") }}</p>
        <VBtn variant="outlined" color="brand" :href="organization.create_drive_url">{{ t("dashboard.create_new_drive") }}</VBtn>
      </div>
      <div class="v-col v-col--cols-12 v-col--cols-md-4">
        <h6><strong>{{ t("dashboard.step_share") }}</strong></h6>
        <p>{{ t("dashboard.step_share_text") }}: <a :href="organization.map_url">{{ mapAddress }}</a></p>
        <VBtn variant="outlined" color="brand" :href="organization.map_url">{{ t("dashboard.view_all_maps") }}</VBtn>
      </div>
    </div>
  </div>
</template>
