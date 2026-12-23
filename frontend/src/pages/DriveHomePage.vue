<script setup>
/* One drive: its details and the links to share. */
import { useI18n } from "vue-i18n";
import { VBtn } from "vuetify/components/VBtn";
import { VChip } from "vuetify/components/VChip";
import { requestJson } from "../api_client.js";
import ConfirmButton from "../components/shared/ConfirmButton.vue";
import { showToast, showToastOnNextPage } from "../composables/toast.js";

const props = defineProps({ pageData: { type: Object, required: true } });
const { t } = useI18n();
const drive = props.pageData;
const absolute = (path) => new URL(path, window.location.origin).href;

const copyPublicLink = async () => {
  await navigator.clipboard.writeText(absolute(drive.public_url));
  showToast(t("toast.link_copied"));
};
const deleteDrive = async () => {
  await requestJson(drive.api_url, { method: "DELETE" });
  showToastOnNextPage(t("toast.drive_deleted"));
  window.location.href = drive.organization.home_url;
};
</script>

<template>
  <div class="v-container dashboard-page">
    <p><a :href="drive.organization.home_url"><i class="fa fa-chevron-left"></i> {{ drive.organization.name }}</a></p>
    <h4>{{ drive.name }}</h4>
    <VChip v-if="drive.private" size="small">{{ t("dashboard.private_drive") }}</VChip>
    <p><strong>{{ t("dashboard.state") }}:</strong> {{ drive.state }}</p>
    <p><strong>{{ t("dashboard.description") }}:</strong> {{ drive.description }}</p>
    <p v-if="drive.require_user_addresses">{{ t("dashboard.drive_requires_addresses") }}</p>
    <div class="d-flex flex-wrap ga-2">
      <VBtn variant="outlined" color="brand" :href="drive.edit_url">{{ t("dashboard.edit_details") }}</VBtn>
      <ConfirmButton
        :label="t('dashboard.delete')"
        :question="t('dashboard.delete_drive_question')"
        :explanation="t('dashboard.delete_drive_explanation')"
        :confirm-label="t('dashboard.delete_drive_confirm')"
        @confirm="deleteDrive"
      />
    </div>

    <div class="v-row mt-6">
      <div class="v-col v-col--cols-12 v-col--cols-md-6">
        <h6><strong>{{ t("dashboard.gather_submissions") }}</strong></h6>
        <p>{{ t("dashboard.share_drive_link") }}: <a :href="drive.public_url">{{ absolute(drive.public_url) }}</a></p>
        <VBtn color="brand" @click="copyPublicLink">{{ t("dashboard.copy_link") }}</VBtn>
      </div>
      <div class="v-col v-col--cols-12 v-col--cols-md-6">
        <h6><strong>{{ drive.private ? t("dashboard.view_your_drive") : t("dashboard.view_and_share_your_drive") }}</strong></h6>
        <p>
          {{ drive.private ? t("dashboard.map_for_admins") : t("dashboard.map_is_live") }}
          <a :href="drive.map_url">{{ absolute(drive.map_url) }}</a>
        </p>
        <p v-if="drive.private">
          {{ t("dashboard.only_invited") }} <a :href="drive.invite_url">{{ t("dashboard.manage_invite_list") }}</a>
        </p>
        <VBtn color="brand" :href="drive.map_url">{{ t("dashboard.view_maps") }}</VBtn>
      </div>
    </div>
  </div>
</template>
