<script setup>
/* An organization's members, and a form that makes someone with an account an admin. */
import { ref } from "vue";
import { useI18n } from "vue-i18n";
import { VAlert } from "vuetify/components/VAlert";
import { VBtn } from "vuetify/components/VBtn";
import { VTextField } from "vuetify/components/VTextField";
import { requestJson } from "../api_client.js";
import { useApiForm } from "../composables/api_form.js";
import { showToast } from "../composables/toast.js";

const props = defineProps({ pageData: { type: Object, required: true } });
const { t, locale } = useI18n();
const { isSending, fieldErrors, generalError, submit } = useApiForm();

const organization = props.pageData.organization;
const membersUrl = `${organization.api_url}members/`;
const members = ref(props.pageData.members);
const email = ref("");

const formatDate = (isoDate) => new Date(`${isoDate}T00:00:00`).toLocaleDateString(locale.value);

const addAdmin = async () => {
  await submit(async () => {
    await requestJson(membersUrl, { method: "POST", body: { email: email.value } });
    members.value = (await requestJson(membersUrl)).members;
    email.value = "";
    showToast(t("dashboard.admin_added"));
  });
};
</script>

<template>
  <div class="v-container dashboard-page">
    <p><a :href="organization.home_url"><i class="fa fa-chevron-left"></i> {{ organization.name }}</a></p>
    <h4>{{ t("dashboard.manage_users") }}</h4>
    <hr />
    <table class="dashboard-table">
      <thead>
        <tr>
          <th>{{ t("dashboard.username") }}</th>
          <th>{{ t("dashboard.permissions") }}</th>
          <th>{{ t("dashboard.date_joined") }}</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="member in members" :key="member.id">
          <td>{{ member.username }}</td>
          <td>{{ member.is_org_admin ? t("dashboard.admin") : t("dashboard.member") }}</td>
          <td>{{ formatDate(member.date_joined) }}</td>
        </tr>
      </tbody>
    </table>

    <form class="dashboard-form mt-8" @submit.prevent="addAdmin">
      <h5>{{ t("dashboard.add_admins") }}</h5>
      <VTextField v-model="email" type="email" :label="t('dashboard.email')" required :error-messages="fieldErrors.email" />
      <VAlert v-if="generalError" type="error" class="mb-4">{{ generalError }}</VAlert>
      <VBtn type="submit" color="brand" :loading="isSending">{{ t("dashboard.submit") }}</VBtn>
    </form>
  </div>
</template>
