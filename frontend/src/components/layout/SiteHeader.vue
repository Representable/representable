<script setup>
/* The navbar and the cookie banner. */
import { ref } from "vue";
import { VBtn } from "vuetify/components/VBtn";
import { VDivider } from "vuetify/components/VDivider";
import { VSpacer } from "vuetify/components/VGrid";
import { VList, VListGroup, VListItem } from "vuetify/components/VList";
import { VMenu } from "vuetify/components/VMenu";
import { VSheet } from "vuetify/components/VSheet";
import AppShell from "./AppShell.vue";

const props = defineProps({ site: { type: Object, required: true } });

const isMenuOpen = ref(false);
// setConsentTrue and setConsentFalse live in mixpanel.js, which remembers the answer
const isBannerShown = ref(localStorage.getItem("user_consent") === null);
function answerConsent(isAccepted) {
  if (isAccepted) window.setConsentTrue();
  else window.setConsentFalse();
  isBannerShown.value = false;
}

const linkProps = (item) =>
  item.external ? { href: item.url, target: "_blank", rel: "noopener noreferrer" } : { href: item.url };
const track = (item) => item.track && window.mixpanel?.track(item.track);

const languageForm = ref(null);
const chosenLanguage = ref("");
function setLanguage(code) {
  chosenLanguage.value = code;
  // wait for the hidden field to take the value
  setTimeout(() => languageForm.value.submit());
}
</script>

<template>
  <AppShell class="site-shell">
    <header class="site-header d-flex align-center px-4">
      <a :href="site.home_url" class="d-flex align-center ga-2">
        <img class="navbar-logo" :src="site.logo_url" alt="representable logo" />
        <img :src="site.wordmark_url" alt="representable" />
      </a>

      <!-- pages sit beside the logo; language, account and the main action at the far end -->
      <nav class="d-none d-lg-flex align-center ga-1 flex-grow-1 ml-6">
        <template v-for="item in site.nav" :key="item.title">
          <VMenu v-if="item.children">
            <template #activator="{ props: activator }">
              <VBtn v-bind="activator" variant="text" append-icon="fas fa-angle-down">{{ item.title }}</VBtn>
            </template>
            <VList>
              <VListItem v-for="child in item.children" :key="child.url" v-bind="linkProps(child)" :title="child.title" />
            </VList>
          </VMenu>
          <VBtn v-else variant="text" v-bind="linkProps(item)">{{ item.title }}</VBtn>
        </template>

        <VSpacer />

        <VMenu>
          <template #activator="{ props: activator }">
            <VBtn v-bind="activator" variant="text" append-icon="fas fa-angle-down">{{ site.language }}</VBtn>
          </template>
          <VList>
            <VListItem v-for="language in site.languages" :key="language.code" :title="language.title" @click="setLanguage(language.code)" />
          </VList>
        </VMenu>

        <VMenu v-if="site.account">
          <template #activator="{ props: activator }">
            <VBtn v-bind="activator" variant="text" append-icon="fas fa-angle-down">{{ site.account.title }}</VBtn>
          </template>
          <VList>
            <VListItem v-for="child in site.account.children" :key="child.url" v-bind="linkProps(child)" :title="child.title" />
          </VList>
        </VMenu>

        <VBtn
          v-for="action in site.actions"
          :key="action.title"
          :variant="action.variant"
          color="brand"
          rounded="pill"
          class="ml-2"
          :href="action.url"
          @click="track(action)"
        >
          {{ action.title }}
        </VBtn>
      </nav>

      <VBtn
        class="d-lg-none ml-auto"
        variant="text"
        icon="fas fa-bars"
        aria-label="Toggle navigation"
        :aria-expanded="isMenuOpen"
        @click="isMenuOpen = !isMenuOpen"
      />
    </header>

    <VSheet v-if="isMenuOpen" class="d-lg-none" border="b">
      <VList>
        <VListItem v-for="action in site.actions" :key="action.title" :href="action.url" :title="action.title" base-color="brand" @click="track(action)" />
        <VDivider class="my-2" />
        <template v-for="item in [...site.nav, ...(site.account ? [site.account] : [])]" :key="item.title">
          <VListGroup v-if="item.children" :value="item.title">
            <template #activator="{ props: activator }">
              <VListItem v-bind="activator" :title="item.title" />
            </template>
            <VListItem v-for="child in item.children" :key="child.url" v-bind="linkProps(child)" :title="child.title" />
          </VListGroup>
          <VListItem v-else v-bind="linkProps(item)" :title="item.title" />
        </template>
        <VDivider class="my-2" />
        <VListItem v-for="language in site.languages" :key="language.code" :title="language.title" @click="setLanguage(language.code)" />
      </VList>
    </VSheet>

    <form ref="languageForm" :action="site.set_language_url" method="post" hidden>
      <input type="hidden" name="csrfmiddlewaretoken" :value="site.csrf_token" />
      <input type="hidden" name="language" :value="chosenLanguage" />
    </form>

    <VSheet v-if="isBannerShown" color="grey-lighten-3" class="consent-banner text-center pa-3">
      <VBtn class="consent-close" variant="text" size="small" icon="fas fa-times" aria-label="Close" @click="answerConsent(false)" />
      <p class="text-title-small">Notice about cookies and privacy</p>
      <p class="text-body-small my-1">
        Representable.org uses third-party cookies to improve our website experience and understand our traffic. To
        opt in, press on the button below.
      </p>
      <VBtn color="brand" size="small" @click="answerConsent(true)">Accept</VBtn>
    </VSheet>
  </AppShell>
</template>

<style>
.site-shell {
  background: white !important;
}

.site-header {
  min-height: 72px;
}

.consent-close {
  position: absolute;
  top: 0.25rem;
  right: 0.5rem;
}
</style>
