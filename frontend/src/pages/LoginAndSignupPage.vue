<script setup>
/* Signing up and logging in, side by side. */
import { reactive, ref } from "vue";
import { useI18n } from "vue-i18n";
import { authErrorsByField, requestAuth } from "../allauth_client.js";

const props = defineProps({ pageData: { type: Object, required: true } });
const { t } = useI18n();

const signup = reactive({ email: "", password: "", passwordAgain: "", errors: [], isSending: false });
const login = reactive({ email: "", password: "", errors: [], isSending: false });
const signupForm = ref(null);
const loginForm = ref(null);
const isSignupAddress = window.location.pathname.includes("signup");

const signIn = async (form, path) => {
  form.errors = [];
  form.isSending = true;
  try {
    await requestAuth(path, { method: "POST", body: { email: form.email, password: form.password } });
    window.location.href = props.pageData.next_url || "/";
  } catch (error) {
    const errorsByField = authErrorsByField(error);
    form.errors = Object.values(errorsByField).flat();
    if (!form.errors.length) form.errors = [t("request_failed")];
    form.isSending = false;
  }
};
const submitSignup = () => {
  if (signup.password !== signup.passwordAgain) {
    signup.errors = [t("account.passwords_differ")];
    return;
  }
  signIn(signup, "/auth/signup");
};
const submitLogin = () => signIn(login, "/auth/login");

const goTo = (form) => {
  form.scrollIntoView({ behavior: "smooth" });
  form.querySelector("input").focus({ preventScroll: true });
};
</script>

<template>
  <div class="v-container">
    <div v-if="pageData.next_url" class="v-row v-row--density-default">
      <div class="v-col redirect-banner">
        <div class="alert alert-info" role="alert">{{ t("account.before_you_start") }}</div>
      </div>
    </div>
    <div class="v-row v-row--density-default">
      <div class="v-col auth-wrap v-col--cols-12 v-col--cols-sm-9 v-col--cols-md-7 v-col--cols-lg-5 mx-auto">
        <p class="text-start privacy-note">{{ t("account.privacy_note") }}</p>
        <a :href="pageData.google_login_url" class="v-btn v-btn--density-default v-btn--size-large v-btn--variant-outlined rounded-pill my-3">
          <img src="/static/img/google-icon.svg" width="16" height="16" alt="" class="me-2" />{{ t("account.sign_up_with_google") }}
        </a>
        <form ref="signupForm" class="auth-form" @submit.prevent="submitSignup">
          <div v-if="signup.errors.length" class="alert alert-danger text-start" role="alert">
            <p v-for="message in signup.errors" :key="message">{{ message }}</p>
          </div>
          <label class="auth-form-label" for="signup-email">{{ t("account.email") }}</label>
          <div class="field-wrap">
            <input id="signup-email" v-model="signup.email" type="email" autocomplete="email" required :autofocus="isSignupAddress" />
          </div>
          <label class="auth-form-label" for="signup-password">{{ t("account.password") }}</label>
          <div class="field-wrap">
            <input id="signup-password" v-model="signup.password" type="password" autocomplete="new-password" required />
          </div>
          <label class="auth-form-label" for="signup-password-again">{{ t("account.password_again") }}</label>
          <div class="field-wrap">
            <input id="signup-password-again" v-model="signup.passwordAgain" type="password" autocomplete="new-password" required />
          </div>
          <div class="auth-btn-wrap">
            <button class="v-btn v-btn--density-default v-btn--size-large rounded-pill v-btn--variant-flat bg-brand text-uppercase auth-btn" type="submit" :disabled="signup.isSending">
              {{ t("account.sign_up") }}
            </button>
          </div>
          <a class="auth-link to-auth-link" href="#login" @click.prevent="goTo(loginForm)">{{ t("account.have_account_log_in") }}</a>
        </form>
      </div>
      <div class="v-col auth-divider-wrap v-col--cols-12 v-col--cols-lg-1">
        <div class="auth-divider d-none d-lg-block"></div>
      </div>
      <div class="v-col auth-wrap v-col--cols-12 v-col--cols-sm-9 v-col--cols-md-7 v-col--cols-lg-5 mx-auto">
        <div class="text-start">{{ t("account.have_account") }}</div>
        <a :href="pageData.google_login_url" class="v-btn v-btn--density-default v-btn--size-large v-btn--variant-outlined rounded-pill my-3">
          <img src="/static/img/google-icon.svg" width="16" height="16" alt="" class="me-2" />{{ t("account.log_in_with_google") }}
        </a>
        <h3 class="my-2">{{ t("account.or") }}</h3>
        <form ref="loginForm" class="auth-form" @submit.prevent="submitLogin">
          <div v-if="login.errors.length" class="alert alert-danger text-start" role="alert">
            <p v-for="message in login.errors" :key="message">{{ message }}</p>
          </div>
          <label class="auth-form-label" for="login-email">{{ t("account.email") }}</label>
          <div class="field-wrap">
            <input id="login-email" v-model="login.email" type="email" autocomplete="username" required :autofocus="!isSignupAddress" />
          </div>
          <label class="auth-form-label" for="login-password">{{ t("account.password") }}</label>
          <div class="field-wrap">
            <input id="login-password" v-model="login.password" type="password" autocomplete="current-password" required />
          </div>
          <div class="text-start"><a class="auth-link" href="/accounts/password/reset/">{{ t("account.forgot_password") }}</a></div>
          <div class="auth-btn-wrap">
            <button class="v-btn v-btn--density-default v-btn--size-large rounded-pill v-btn--variant-flat bg-brand text-uppercase auth-btn" type="submit" :disabled="login.isSending">
              {{ t("account.log_in") }}
            </button>
          </div>
          <a class="auth-link to-auth-link" href="#signup" @click.prevent="goTo(signupForm)">{{ t("account.no_account_sign_up") }}</a>
        </form>
      </div>
    </div>
  </div>
</template>
