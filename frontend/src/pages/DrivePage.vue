<script setup>
/* The public page of one mapping drive. */
import { onMounted, ref } from "vue";
import { useI18n } from "vue-i18n";
import { VBtn } from "vuetify/components/VBtn";
import { VCol, VContainer, VRow } from "vuetify/components/VGrid";
import AppShell from "../components/layout/AppShell.vue";
import RedistrictingInfo from "../components/info/RedistrictingInfo.vue";
import peopleImage from "../../../main/static/img/home-people.svg";
import describeShapesImage from "../../../main/static/img/home-shapes-1.svg";
import drawShapesImage from "../../../main/static/img/home-shapes-3.svg";
import shareShapesImage from "../../../main/static/img/home-shapes-2.svg";
import verifiedImage from "../../../main/static/img/verified.svg";

const props = defineProps({ pageData: { type: Object, required: true } });
const { t } = useI18n();

const drive = props.pageData;
const detailsSection = ref(null);

const scrollToDetails = () => detailsSection.value.scrollIntoView({ behavior: "smooth" });

onMounted(() =>
  window.mixpanel?.track("Drive Page Loaded", {
    drive_id: drive.id,
    drive_name: drive.name,
    organization_id: drive.organization.id,
    organization_name: drive.organization.name,
  })
);
</script>

<template>
  <AppShell class="drive-page">
      <VContainer id="home-bg" fluid class="text-center">
        <div class="mt-sm-12 mobile-padding-x mobile-padding-top">
          <img class="w-50" :src="peopleImage" alt="people together holding shapes" />
          <span id="home-mapping-am" class="d-block font-large-mobile font-weight-bold dark-blue-text">{{ t("drive_page.mapping_america") }}</span>
          <i18n-t keypath="drive_page.tagline" tag="span" class="d-block heading-1 btn-ls-md font-medium-mobile dark-blue-text">
            <template #community><b>{{ t("drive_page.tagline_community") }}</b></template>
          </i18n-t>
        </div>
        <VBtn size="large" rounded="pill" color="brand" class="mt-4 font-weight-bold btn-ls-lg font-medium-mobile" :href="drive.add_community_url">
          {{ t("drive_page.get_started") }}
        </VBtn>
        <div class="pt-12">
          <VBtn variant="text" icon="fas fa-chevron-down" size="x-large" color="brand" aria-label="Scroll to drive details" @click="scrollToDetails" />
        </div>
      </VContainer>

      <div class="bg-white">
        <VContainer class="mb-md-12 gray-text">
          <VRow class="pt-4 pt-md-12 px-md-12 mt-12">
            <VCol cols="3" sm="2"><img class="w-100 pt-4 pt-md-0" :src="describeShapesImage" alt="" /></VCol>
            <VCol cols="9" sm="4" class="my-auto">
              <h1 class="drive-step-title font-medium-mobile">{{ t("drive_page.describe_title") }}</h1>
              <h3 class="font-small-mobile font-weight-light">{{ t("drive_page.describe_text") }}</h3>
            </VCol>
            <VCol cols="3" sm="2"><img class="w-100 pt-4 pt-md-0" :src="drawShapesImage" alt="" /></VCol>
            <VCol cols="9" sm="4" class="my-auto">
              <h1 class="drive-step-title font-medium-mobile">{{ t("drive_page.draw_title") }}</h1>
              <h3 class="font-small-mobile font-weight-light">{{ t("drive_page.draw_text") }}</h3>
            </VCol>
          </VRow>
          <VRow class="pb-md-4">
            <VCol cols="3" sm="2" offset-sm="3"><img class="w-100 pt-4 pt-md-0" :src="shareShapesImage" alt="" /></VCol>
            <VCol cols="9" sm="4" class="my-auto">
              <h1 class="drive-step-title font-medium-mobile">{{ t("drive_page.share_title") }}</h1>
              <h3 class="font-small-mobile font-weight-light">{{ t("drive_page.share_text") }}</h3>
            </VCol>
          </VRow>
        </VContainer>
      </div>

      <div id="state-info-gradient" class="py-4"></div>
      <div id="state-info-bg2" ref="detailsSection" class="dark-gray-text px-4 px-md-12 pt-12">
        <div class="text-center px-md-12 pb-5">
          <h1 class="font-weight-light">{{ drive.name }}</h1>
          <p>
            {{ t("drive_page.organized_by") }}
            <a :href="drive.organization.page_url">
              {{ drive.organization.name }}
              <img v-if="drive.organization.is_verified" class="verified-logo" :src="verifiedImage" alt="verified check mark" />
            </a>
            in {{ drive.state_abbreviation }}
          </p>
          <hr class="line-break" />
          <p v-if="drive.description" class="mx-lg-12 px-lg-12 pb-lg-6 text-break">{{ drive.description }}</p>
          <p class="drive-partnership mx-lg-12 px-lg-12 pb-lg-6">{{ t("drive_page.partnership") }}</p>
        </div>
        <RedistrictingInfo
          :state-info="drive.state_redistricting_info"
          :custom-info="drive.custom_redistricting_info"
          :organization="drive.organization"
        />

        <div class="text-center mb-6">
          <VBtn id="drive-get-started-btn" size="large" rounded="pill" color="brand" class="mb-12 btn-ls-md drive-new-entry" :href="drive.add_community_url">
            {{ t("drive_page.get_started") }}
          </VBtn>
        </div>
      </div>
  </AppShell>
</template>

<style>
/* #home-bg draws its illustration behind the page, which VApp's own background would hide */
.drive-page.v-application {
  background: transparent;
}

/* translations mark their line breaks with newlines */
.drive-step-title,
.drive-partnership {
  white-space: pre-line;
}
</style>
