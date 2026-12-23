<script setup>
/* Who may submit to a drive. Adding an address here emails it an invitation. */
import { ref } from "vue";
import { useI18n } from "vue-i18n";
import { VAlert } from "vuetify/components/VAlert";
import { VBtn } from "vuetify/components/VBtn";
import { VFileInput } from "vuetify/components/VFileInput";
import { VTextField } from "vuetify/components/VTextField";
import { requestJson } from "../api_client.js";
import ConfirmButton from "../components/shared/ConfirmButton.vue";
import { useApiForm } from "../composables/api_form.js";
import { showToast } from "../composables/toast.js";

const props = defineProps({ pageData: { type: Object, required: true } });
const { t } = useI18n();
const { isSending, fieldErrors, generalError, submit } = useApiForm();

const { drive, organization } = props.pageData;
const allowListUrl = `${drive.api_url}allowlist/`;
const entries = ref(props.pageData.entries);
const email = ref("");
const emailFile = ref(null);

const reload = async () => {
  entries.value = (await requestJson(allowListUrl)).entries;
};
const addEmail = () =>
  submit(async () => {
    await requestJson(allowListUrl, { method: "POST", body: { email: email.value } });
    email.value = "";
    await reload();
    showToast(t("toast.invitation_added"));
  });
const uploadFile = () =>
  submit(async () => {
    const body = new FormData();
    if (emailFile.value) body.append("file", emailFile.value);
    await requestJson(`${allowListUrl}upload/`, { method: "POST", body });
    emailFile.value = null;
    await reload();
    showToast(t("toast.email_list_uploaded"));
  });
const removeEntry = async (entry) => {
  await requestJson(`${allowListUrl}${entry.id}/`, { method: "DELETE" });
  await reload();
  showToast(t("toast.invitation_removed"));
};
</script>

<template>
  <div class="v-container dashboard-page">
    <p>
      <a :href="organization.home_url">{{ organization.name }}</a> /
      <a :href="drive.manage_url">{{ drive.name }}</a>
    </p>
    <h5>{{ t("dashboard.invite_list_for") }} {{ drive.name }}</h5>
    <hr />
    <p>{{ t("dashboard.invitations_are_automatic") }}</p>
    <VAlert v-if="generalError" type="error" class="mb-4">{{ generalError }}</VAlert>

    <form class="dashboard-form" @submit.prevent="uploadFile">
      <h5>{{ t("dashboard.upload_email_list") }}</h5>
      <p>{{ t("dashboard.upload_explanation") }}</p>
      <VFileInput v-model="emailFile" accept=".csv,.txt" :label="t('dashboard.upload_email_list')" :error-messages="fieldErrors.file" />
      <VBtn type="submit" color="brand" :loading="isSending">{{ t("dashboard.upload") }}</VBtn>
    </form>

    <h5 class="mt-8">{{ t("dashboard.invitees") }}</h5>
    <form class="dashboard-form" @submit.prevent="addEmail">
      <VTextField v-model="email" type="email" :label="t('dashboard.add_a_member')" required :error-messages="fieldErrors.email" />
      <VBtn type="submit" color="brand" :loading="isSending">{{ t("dashboard.add") }}</VBtn>
    </form>
    <table class="dashboard-table mt-4">
      <tbody>
        <tr v-for="entry in entries" :key="entry.id">
          <td>{{ entry.email }}</td>
          <td class="text-end">
            <ConfirmButton
              :label="t('dashboard.remove_member')"
              icon="fa fa-trash"
              :question="t('dashboard.remove_member_question')"
              :explanation="t('dashboard.remove_member_explanation')"
              :confirm-label="t('dashboard.remove_member')"
              @confirm="removeEntry(entry)"
            />
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
