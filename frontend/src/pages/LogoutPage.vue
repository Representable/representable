<script setup>
import { useI18n } from "vue-i18n";
import { VBtn } from "vuetify/components/VBtn";
import { requestAuth } from "../allauth_client.js";
import { ApiError } from "../api_client.js";

const { t } = useI18n();

const signOut = async () => {
  try {
    await requestAuth("/auth/session", { method: "DELETE" });
  } catch (error) {
    // allauth answers 401 once nobody is signed in, which is what was asked for
    if (!(error instanceof ApiError && error.status === 401)) throw error;
  }
  window.location.href = "/";
};
</script>

<template>
  <div class="v-container text-center py-12">
    <p class="mb-4">{{ t("account.sure_sign_out") }}</p>
    <VBtn color="brand" @click="signOut">{{ t("account.sign_out") }}</VBtn>
  </div>
</template>
