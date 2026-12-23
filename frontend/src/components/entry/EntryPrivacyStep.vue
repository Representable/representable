<script setup>
import { onMounted, ref } from "vue";
import { useI18n } from "vue-i18n";
import { VCheckbox } from "vuetify/components/VCheckbox";

const props = defineProps({
  answers: { type: Object, required: true },
  errors: { type: Object, required: true },
  organizationName: { type: String, default: "" },
  recaptchaSiteKey: { type: String, default: null },
});

const { t } = useI18n();
const recaptchaContainer = ref(null);

onMounted(() => {
  if (!props.recaptchaSiteKey) return;
  window.onRecaptchaReady = () =>
    window.grecaptcha.render(recaptchaContainer.value, {
      sitekey: props.recaptchaSiteKey,
      callback: (response) => (props.answers.recaptcha_response = response),
      "expired-callback": () => (props.answers.recaptcha_response = ""),
    });
  const script = document.createElement("script");
  script.src = "https://www.google.com/recaptcha/api.js?onload=onRecaptchaReady&render=explicit";
  document.head.append(script);
});
</script>

<template>
  <section>
    <h2 class="text-center mb-4">{{ t("entry.privacy_and_terms") }}</h2>
    <p class="mb-3">{{ t("entry.privacy_text") }}</p>
    <p v-if="organizationName" class="mb-3">{{ t("entry.shared_with_organizers", { organization: organizationName }) }}</p>
    <VCheckbox v-model="answers.has_agreed" :error-messages="errors.has_agreed">
      <template #label><span v-html="t('entry.agree')" @click.stop></span></template>
    </VCheckbox>
    <p class="font-weight-bold">{{ t("entry.submissions_are_final") }}</p>
    <p class="mb-4">{{ t("entry.final_text") }}</p>
    <div ref="recaptchaContainer"></div>
    <p v-if="errors.recaptcha_response" class="text-error" role="alert">{{ errors.recaptcha_response }}</p>
  </section>
</template>
