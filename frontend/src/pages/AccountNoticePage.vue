<script setup>
/* "Check your inbox" and "your password is changed". */
import { useI18n } from "vue-i18n";

defineProps({ pageData: { type: Object, required: true } });
const { t } = useI18n();
const titles = { verification_sent: "verify_email", password_reset_sent: "password_reset", password_changed: "change_your_password" };
</script>

<template>
  <div class="v-container account-narrow text-center py-8">
    <h2>{{ t(`account.${titles[pageData.notice]}`) }}</h2>
    <p class="my-4">{{ t(`account.${pageData.notice}`) }}</p>
    <p v-if="pageData.notice !== 'password_changed'">
      {{ t("account.contact_us") }} <a href="mailto:team@representable.org">team@representable.org</a>
    </p>
  </div>
</template>
