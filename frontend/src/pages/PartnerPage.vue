<script setup>
/* One organization's public profile. */
import { useI18n } from "vue-i18n";
import OrganizationBadges from "../components/info/OrganizationBadges.vue";

defineProps({ pageData: { type: Object, required: true } });
const { t } = useI18n();
</script>

<template>
  <div class="v-container">
    <div class="v-row my-12">
      <div class="v-col v-col--cols-9 mx-auto">
        <h2>
          {{ pageData.name }}
          <img v-if="pageData.is_verified" class="verified-logo" src="/static/img/verified.svg" alt="verified check mark" />
        </h2>
        <hr />
        <OrganizationBadges :states="pageData.states" />
        <p>{{ pageData.description }}</p>
        <a class="v-btn v-btn--density-default v-btn--size-default rounded-pill v-btn--variant-flat bg-grey-darken-1 my-4 me-2" href="/partners/">{{ t("partners.return_to_partners") }}</a>
        <a class="v-btn v-btn--density-default v-btn--size-default rounded-pill v-btn--variant-flat bg-brand my-4 me-2" :href="pageData.map_url">{{ t("partners.map_link") }}</a>
        <a v-if="pageData.ext_link" class="v-btn v-btn--density-default v-btn--size-default rounded-pill v-btn--variant-flat bg-brand" :href="pageData.ext_link">
          {{ t("partners.visit_partner_site") }} <i class="fa fa-arrow-circle-right ms-1"></i>
        </a>
      </div>
    </div>
  </div>
</template>
