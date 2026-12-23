<script setup>
import { VCol, VContainer, VRow } from "vuetify/components/VGrid";
import { VDivider } from "vuetify/components/VDivider";
import AppShell from "./AppShell.vue";

defineProps({ site: { type: Object, required: true } });
</script>

<template>
  <AppShell class="site-shell">
    <footer class="site-footer">
      <VDivider />
      <VContainer max-width="1140" class="py-8">
        <VRow>
          <VCol cols="12" md="3">
            <a :href="site.home_url" class="d-flex align-center ga-2 mb-2">
              <img class="footer-logo" :src="site.logo_url" alt="representable logo" />
              <img class="footer-wordmark" :src="site.wordmark_url" alt="representable" />
            </a>
            <p class="text-medium-emphasis">© Representable 2025</p>
          </VCol>
          <VCol v-for="(column, index) in site.footer_columns" :key="index" cols="6" md="3">
            <p v-for="item in column" :key="item.title">
              <a class="footer-link" :href="item.url" :target="item.external ? '_blank' : undefined" rel="noopener noreferrer">{{ item.title }}</a>
            </p>
            <p v-if="index === site.footer_columns.length - 1" class="mt-4 text-medium-emphasis">
              {{ site.contact_label }} <a href="mailto:team@representable.org">team@representable.org</a>
            </p>
          </VCol>
        </VRow>
      </VContainer>
    </footer>
  </AppShell>
</template>

<style>
.site-footer p {
  margin-bottom: 0;
}

.footer-logo {
  width: 25%;
}

.footer-wordmark {
  width: 70%;
}

.app-page a.footer-link {
  color: #6c757d;
}
</style>
