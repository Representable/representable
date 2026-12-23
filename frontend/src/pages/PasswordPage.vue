<script setup>
/*
 * The four password forms: ask for a reset email ("request"), choose a new one
 * from that email ("reset"), change it ("change") and give a Google account one ("set").
 */
import { reactive, ref } from "vue";
import { useI18n } from "vue-i18n";
import { VAlert } from "vuetify/components/VAlert";
import { VBtn } from "vuetify/components/VBtn";
import { VTextField } from "vuetify/components/VTextField";
import { authErrorsByField, requestAuth } from "../allauth_client.js";

const props = defineProps({ pageData: { type: Object, required: true } });
const { t } = useI18n();
const { mode, reset_key: resetKey } = props.pageData;

const form = reactive({ email: "", currentPassword: "", password: "", passwordAgain: "" });
const errors = ref({});
const isSending = ref(false);
const isDone = ref(false);
const isLinkBad = ref(mode === "reset" && !resetKey);

const actions = {
  request: { path: "/auth/password/request", body: () => ({ email: form.email }), title: "change_your_password", submit: "reset_my_password" },
  reset: { path: "/auth/password/reset", body: () => ({ key: resetKey, password: form.password }), title: "change_password", submit: "change_password" },
  change: {
    path: "/account/password/change",
    body: () => ({ current_password: form.currentPassword, new_password: form.password }),
    title: "change_your_password",
    submit: "change_password",
  },
  set: { path: "/account/password/change", body: () => ({ new_password: form.password }), title: "change_your_password", submit: "set_password" },
};
const action = actions[mode];

const save = async () => {
  errors.value = {};
  if (mode !== "request" && form.password !== form.passwordAgain) {
    errors.value = { passwordAgain: [t("account.passwords_differ")] };
    return;
  }
  isSending.value = true;
  try {
    await requestAuth(action.path, { method: "POST", body: action.body() });
    if (mode === "request") window.location.href = "/accounts/password/reset/done/";
    else if (mode === "reset") window.location.href = "/accounts/password/reset/key/done/";
    else isDone.value = true;
  } catch (error) {
    // allauth answers 401 to a successful reset: the password changed but nobody is signed in
    if (mode === "reset" && error.status === 401) {
      window.location.href = "/accounts/password/reset/key/done/";
      return;
    }
    const errorsByField = authErrorsByField(error);
    if (errorsByField.key) isLinkBad.value = true;
    errors.value = errorsByField;
    if (!Object.keys(errorsByField).length) errors.value = { "": [t("request_failed")] };
  } finally {
    isSending.value = false;
  }
};
</script>

<template>
  <div class="v-container account-narrow">
    <template v-if="isLinkBad">
      <h4>{{ t("account.bad_token") }}</h4>
      <p>{{ t("account.invalid_reset_link") }} <a href="/accounts/password/reset/">{{ t("account.request_new_reset") }}</a></p>
    </template>
    <template v-else>
      <h4>{{ t(`account.${action.title}`) }}</h4>
      <p v-if="mode === 'request'">{{ t("account.forgot_explanation") }}</p>
      <form @submit.prevent="save">
        <VTextField v-if="mode === 'request'" v-model="form.email" type="email" autocomplete="email" :label="t('account.email')" required :error-messages="errors.email" />
        <template v-else>
          <VTextField v-if="mode === 'change'" v-model="form.currentPassword" type="password" autocomplete="current-password" :label="t('account.current_password')" required :error-messages="errors.current_password" />
          <VTextField v-model="form.password" type="password" autocomplete="new-password" :label="t('account.new_password')" required :error-messages="errors.password ?? errors.new_password" />
          <VTextField v-model="form.passwordAgain" type="password" autocomplete="new-password" :label="t('account.new_password_again')" required :error-messages="errors.passwordAgain" />
        </template>
        <VAlert v-if="errors['']" type="error" class="mb-4">{{ errors[""].join(" ") }}</VAlert>
        <VAlert v-if="isDone" type="success" class="mb-4">{{ t("account.password_changed") }}</VAlert>
        <VBtn type="submit" color="brand" :loading="isSending">{{ t(`account.${action.submit}`) }}</VBtn>
      </form>
    </template>
  </div>
</template>
