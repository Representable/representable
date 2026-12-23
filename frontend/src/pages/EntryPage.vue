<script setup>
import { computed, nextTick, onMounted, reactive, ref, watch } from "vue";
import { useI18n } from "vue-i18n";
import { VAlert } from "vuetify/components/VAlert";
import { VBtn } from "vuetify/components/VBtn";
import EntryAddressStep from "../components/entry/EntryAddressStep.vue";
import EntryCommunityStep from "../components/entry/EntryCommunityStep.vue";
import EntryMapStep from "../components/entry/EntryMapStep.vue";
import EntryNameStep from "../components/entry/EntryNameStep.vue";
import EntryPrivacyStep from "../components/entry/EntryPrivacyStep.vue";
import { requestJson } from "../api_client.js";
import { useApiForm } from "../composables/api_form.js";

const props = defineProps({ pageData: { type: Object, required: true } });

const { t } = useI18n();
const { drive, submit_url: submitUrl } = props.pageData;
const { isSending, fieldErrors, generalError, submit } = useApiForm();

const STEPS = ["address", "community", "name", "map", "privacy"];
const step = ref("address");
const hasVisitedMap = ref(false);
const drawing = ref(null);
const mapStep = ref(null);
const errors = ref({});
const answers = reactive({
  user_name: "",
  // most people live in the state they are mapping, so it starts chosen
  address: { street: "", city: "", state: props.pageData.state.abbreviation.toUpperCase(), zipcode: "" },
  comm_activities: "",
  cultural_interests: "",
  economic_interests: "",
  other_considerations: "",
  custom_response: "",
  entry_name: "",
  tags: [],
  has_agreed: false,
  recaptcha_response: "",
});

const trackedSections = new Set();
const track = (event, sectionName) => {
  if (sectionName) {
    if (trackedSections.has(sectionName)) return;
    trackedSections.add(sectionName);
  }
  // "mixpanel" is a global from the base template
  window.mixpanel?.track(event, {
    drive_id: drive?.id ?? "",
    drive_name: drive?.name ?? "",
    organization_id: drive?.organization_id ?? "",
    organization_name: drive?.organization_name ?? "",
    ...(sectionName && { field_id: sectionName }),
  });
};
onMounted(() => track("Entry Page Loaded"));

/** What is wrong on each step that the person can leave with NEXT. */
const checks = {
  address() {
    const found = {};
    if (!answers.user_name.trim()) found.user_name = t("entry.need_name");
    const isRequired = drive?.require_user_addresses ?? true;
    if (isRequired && Object.values(answers.address).some((value) => !value.trim())) found.address = t("entry.need_address");
    return found;
  },
  community() {
    const testimony = ["comm_activities", "cultural_interests", "economic_interests", "other_considerations", "custom_response"];
    return testimony.some((name) => answers[name].trim()) ? {} : { interests: t("entry.need_one_interest") };
  },
  name: () => (answers.entry_name.trim() ? {} : { entry_name: t("entry.need_community_name") }),
  privacy() {
    const found = {};
    if (!answers.has_agreed) found.has_agreed = t("entry.need_agreement");
    if (props.pageData.recaptcha_site_key && !answers.recaptcha_response) found.recaptcha_response = t("entry.need_recaptcha");
    return found;
  },
};

const goTo = async (nextStep) => {
  step.value = nextStep;
  errors.value = {};
  if (nextStep === "map") hasVisitedMap.value = true;
  if (nextStep === "community") track("Entry Survey Loaded");
  await nextTick();
  window.scrollTo(0, 0);
};
const stepIndex = computed(() => STEPS.indexOf(step.value));
const next = () => {
  errors.value = checks[step.value]();
  if (!Object.keys(errors.value).length) goTo(STEPS[stepIndex.value + 1]);
};
const back = () => goTo(STEPS[stepIndex.value - 1]);

const onDrawingSaved = (savedDrawing) => {
  drawing.value = savedDrawing;
  track("Map Drawing Successful");
  goTo("privacy");
};

// the server is the last word, so its complaints are shown beside the fields
watch(fieldErrors, (serverErrors) => {
  if (Object.keys(serverErrors).length) errors.value = serverErrors;
});
const serverErrorMessages = computed(() => Object.values(fieldErrors.value).flat().join(" "));

const send = async () => {
  errors.value = checks.privacy();
  if (Object.keys(errors.value).length) return;
  track("Entry Form Submitted");
  let submissionUrl;
  const isSaved = await submit(async () => {
    const { has_agreed, ...submitted } = answers;
    ({ submission_url: submissionUrl } = await requestJson(submitUrl, {
      method: "POST",
      body: { ...submitted, ...drawing.value },
    }));
  });
  if (isSaved) {
    mapStep.value.clearStoredDrawing();
    window.location.href = submissionUrl;
  }
};
</script>

<template>
  <ol class="step-progress" :aria-label="`${stepIndex + 1} / ${STEPS.length}`">
    <li v-for="(name, index) in STEPS" :key="name" :class="{ done: index <= stepIndex }" :aria-current="index === stepIndex ? 'step' : undefined">
      <i v-if="index === STEPS.length - 1" class="fas fa-check"></i>
      <template v-else>{{ index + 1 }}</template>
    </li>
  </ol>

  <EntryMapStep
    v-if="hasVisitedMap"
    v-show="step === 'map'"
    ref="mapStep"
    :entry-data="pageData"
    :answers="answers"
    @saved="onDrawingSaved"
    @back="back"
    @track="track"
  />

  <form v-if="step !== 'map'" class="entry-form" novalidate @submit.prevent="step === 'privacy' ? send() : next()">
    <EntryAddressStep v-if="step === 'address'" :answers="answers" :errors="errors" :is-address-required="drive?.require_user_addresses ?? true" />
    <EntryCommunityStep v-else-if="step === 'community'" :answers="answers" :errors="errors" :drive="drive" @track="track" />
    <EntryNameStep v-else-if="step === 'name'" :answers="answers" :errors="errors" :all-topics="pageData.tags" :popular-topics="pageData.popular_tags" />
    <template v-else>
      <VAlert v-if="generalError || serverErrorMessages" type="error" variant="tonal" class="mb-4">{{ generalError || serverErrorMessages }}</VAlert>
      <EntryPrivacyStep :answers="answers" :errors="errors" :organization-name="drive?.organization_name" :recaptcha-site-key="pageData.recaptcha_site_key" />
    </template>

    <div class="d-flex justify-center ga-4 mt-8">
      <VBtn v-if="step !== 'address'" variant="outlined" color="brand" rounded="pill" size="large" @click="back">{{ t("entry.back") }}</VBtn>
      <VBtn type="submit" variant="flat" color="brand" rounded="pill" size="large" :loading="isSending">
        {{ t(step === "privacy" ? "entry.submit" : "entry.next") }}
      </VBtn>
    </div>
  </form>
</template>

<style scoped>
.step-progress { display: flex; justify-content: center; gap: 24px; list-style: none; margin: 16px 0; padding: 0; }
.step-progress li { display: flex; align-items: center; justify-content: center; width: 32px; height: 32px; border: 2px solid #14a098; border-radius: 50%; color: #0b6e69; }
.step-progress li.done { background: #14a098; color: #fff; }
.entry-form { max-width: 720px; margin: 0 auto; padding: 8px 16px 64px; }
</style>
