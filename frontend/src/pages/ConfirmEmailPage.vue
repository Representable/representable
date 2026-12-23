<script setup>
/* Where the link in a verification email leads. */
import { ref } from "vue";
import { useI18n } from "vue-i18n";
import { VBtn } from "vuetify/components/VBtn";
import { authErrorsByField, requestAuth } from "../allauth_client.js";

const props = defineProps({ pageData: { type: Object, required: true } });
const { t } = useI18n();

// null while asking, then the address the link is for, or false if the link is no good
const email = ref(null);
const isSending = ref(false);

fetch("/_allauth/browser/v1/auth/email/verify", { headers: { "X-Email-Verification-Key": props.pageData.key } })
  .then((response) => (response.ok ? response.json() : null))
  .then((body) => {
    email.value = body?.data.email ?? false;
  });

const confirmEmail = async () => {
  isSending.value = true;
  try {
    await requestAuth("/auth/email/verify", { method: "POST", body: { key: props.pageData.key } });
  } catch (error) {
    // allauth answers 401 when the address is verified but nobody is signed in
    if (error.status !== 401) {
      authErrorsByField(error);
      email.value = false;
      return;
    }
  }
  window.location.href = "/";
};
</script>

<template>
  <div class="v-container text-center py-8">
    <h2>{{ t("account.confirm_email_address") }}</h2>
    <template v-if="email">
      <p class="my-4">{{ t("account.please_confirm") }} <a :href="`mailto:${email}`">{{ email }}</a></p>
      <VBtn color="brand" :loading="isSending" @click="confirmEmail">{{ t("account.finish_sign_up") }}</VBtn>
      <p class="mt-4"><i class="fa fa-info-circle me-1"></i>{{ t("account.privacy_note") }}</p>
    </template>
    <p v-else-if="email === false" class="my-4">
      {{ t("account.confirmation_expired") }} <a href="/accounts/email/">{{ t("account.request_new_confirmation") }}</a>
    </p>
  </div>
</template>
