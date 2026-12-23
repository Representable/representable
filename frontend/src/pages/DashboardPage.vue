<script setup>
/* The signed-in user's organizations and account settings. */
import { ref } from "vue";
import { useI18n } from "vue-i18n";
import { VBtn } from "vuetify/components/VBtn";

defineProps({ pageData: { type: Object, required: true } });
const { t } = useI18n();

// mixpanel.js keeps the answer to the cookie banner; no answer yet means nothing to change
const readConsent = () => JSON.parse(localStorage.getItem("user_consent"));
const hasConsented = ref(readConsent());
const setConsent = (isAccepted) => {
  if (isAccepted) window.setConsentTrue();
  else window.setConsentFalse();
  hasConsented.value = readConsent();
};
</script>

<template>
  <div class="v-container dashboard-page">
    <h4>{{ t("dashboard.dashboard") }}</h4>
    <hr />
    <section class="my-6">
      <h5>{{ t("dashboard.organizations") }}</h5>
      <ul v-if="pageData.organizations.length" class="pl-6">
        <li v-for="organization in pageData.organizations" :key="organization.id" class="my-2">
          {{ organization.name }}
          <VBtn class="ms-3" color="brand" size="small" :href="organization.home_url">
            {{ t("dashboard.manage") }} <i class="fa fa-arrow-circle-right ms-1"></i>
          </VBtn>
        </li>
      </ul>
      <p v-else>{{ t("dashboard.no_organizations") }}</p>
      <VBtn color="brand" href="/dashboard/partners/create/">{{ t("dashboard.create_new") }}</VBtn>
    </section>
    <section class="my-6">
      <h5>{{ t("dashboard.quick_links") }}</h5>
      <hr />
      <div class="d-flex flex-wrap ga-2">
        <VBtn variant="outlined" color="brand" href="/dashboard/partners/create/">{{ t("dashboard.create_organization") }}</VBtn>
        <VBtn variant="outlined" color="brand" href="/entry/">{{ t("dashboard.create_entry") }}</VBtn>
        <VBtn variant="outlined" color="brand" href="/review/">{{ t("dashboard.my_communities") }}</VBtn>
      </div>
    </section>
    <section class="my-6">
      <h5>{{ t("dashboard.account_settings") }}</h5>
      <hr />
      <h6>{{ t("dashboard.reset_password") }}</h6>
      <p>{{ t("dashboard.reset_password_explanation") }}</p>
      <VBtn color="brand" href="/accounts/password/reset/">{{ t("dashboard.reset_password") }}</VBtn>
      <template v-if="hasConsented !== null">
        <hr class="my-4" />
        <h6>{{ t("dashboard.cookie_settings") }}</h6>
        <p>{{ t("dashboard.cookie_explanation") }}</p>
        <p>{{ hasConsented ? t("dashboard.opted_in") : t("dashboard.opted_out") }}</p>
        <VBtn color="brand" variant="outlined" @click="setConsent(!hasConsented)">
          {{ hasConsented ? t("dashboard.opt_out") : t("dashboard.opt_in") }}
        </VBtn>
      </template>
    </section>
  </div>
</template>
