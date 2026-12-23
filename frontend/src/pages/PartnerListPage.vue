<script setup>
/* Every organization using Representable. */
import { useI18n } from "vue-i18n";
import OrganizationBadges from "../components/info/OrganizationBadges.vue";

defineProps({ pageData: { type: Array, required: true } });
const { t } = useI18n();
</script>

<template>
  <div class="v-container">
    <div class="v-row">
      <div class="v-col v-col--cols-12 v-col--cols-lg-9 mx-auto">
        <h1 class="font-weight-light">{{ t("partners.title") }}</h1>
        <p>{{ t("partners.introduction") }} <a href="/partners/welcome/">{{ t("partners.here") }}</a>!</p>
        <div v-for="organization in pageData" :key="organization.id" class="v-card v-card--variant-flat card-signin my-4">
          <div class="v-card-text">
            <h5>
              <a :href="organization.page_url">{{ organization.name }}</a>
              <img v-if="organization.is_verified" class="verified-logo ms-1" src="/static/img/verified.svg" alt="verified check mark" />
            </h5>
            <hr />
            <OrganizationBadges :states="organization.states" />
            <p>{{ organization.description }}</p>
            <a class="v-btn v-btn--density-default v-btn--size-default rounded-pill v-btn--variant-flat bg-brand my-4 me-2" :href="organization.page_url">{{ t("partners.more_details") }}</a>
            <a v-if="organization.ext_link" class="v-btn v-btn--density-default v-btn--size-default rounded-pill v-btn--variant-flat bg-brand" :href="organization.ext_link">
              {{ t("partners.partner_site") }} <i class="fa fa-arrow-circle-right ms-1"></i>
            </a>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
