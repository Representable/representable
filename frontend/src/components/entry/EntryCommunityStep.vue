<script setup>
import { ref } from "vue";
import { useI18n } from "vue-i18n";
import { VAlert } from "vuetify/components/VAlert";
import { VExpansionPanel, VExpansionPanels } from "vuetify/components/VExpansionPanel";
import { VTextarea } from "vuetify/components/VTextarea";
import ExampleCommunityDialog from "./ExampleCommunityDialog.vue";

defineProps({
  answers: { type: Object, required: true },
  errors: { type: Object, required: true },
  drive: { type: Object, default: null },
});
const emit = defineEmits(["track"]);

const { t } = useI18n();

const coiExamples = [
  { text: "entry.people_you_would_choose", image: "voting.svg" },
  { text: "entry.your_neighborhood", image: "city_icon-2.svg" },
  { text: "entry.local_group", image: "community_input.svg" },
];
const sections = [
  { name: "comm_activities", title: "entry.activities", placeholder: "entry.activities_placeholder", questions: ["entry.activities_question_1", "entry.activities_question_2"], examplesTitle: "entry.activities_examples_title", examples: "entry.activities_examples" },
  { name: "cultural_interests", title: "entry.cultural", placeholder: "entry.cultural_placeholder", questions: ["entry.cultural_question_1", "entry.cultural_question_2"], examplesTitle: "entry.cultural_examples_title", examples: "entry.cultural_examples" },
  { name: "economic_interests", title: "entry.economic", placeholder: "entry.economic_placeholder", help: "entry.economic_help" },
  { name: "other_considerations", title: "entry.needs", placeholder: "entry.needs_placeholder", questions: ["entry.needs_question_1", "entry.needs_question_2", "entry.needs_question_3"], examplesTitle: "entry.needs_examples_title", examples: "entry.needs_examples" },
];
const openSections = ref([]);
const openSection = (name) => {
  if (!openSections.value.includes(name)) openSections.value.push(name);
  emit("track", "Entry Page Section Focus", name);
};
</script>

<template>
  <section>
    <p class="text-center text-medium-emphasis">{{ t("entry.step_2") }}</p>
    <h2 class="text-center mb-4">{{ t("entry.what_unites") }}</h2>
    <div class="d-flex justify-center mb-4"><ExampleCommunityDialog /></div>

    <VExpansionPanels class="mb-4" flat @update:model-value="(opened) => opened === 0 && emit('track', 'Clicked on COI def in state')">
      <VExpansionPanel :title="t('entry.what_is_coi')">
        <template #text>
          <p class="mb-2" v-html="t('entry.coi_definition')"></p>
          <p class="font-weight-bold mb-2">{{ t("entry.coi_can_include") }}</p>
          <div class="v-row text-center">
            <div v-for="example in coiExamples" :key="example.text" class="v-col v-col--cols-12 v-col--cols-md-4">
              <p>{{ t(example.text) }}</p>
              <img :src="`/static/img/${example.image}`" alt="" class="coi-image" />
            </div>
          </div>
        </template>
      </VExpansionPanel>
    </VExpansionPanels>

    <p class="mb-3" v-html="t('entry.respond_to_one')"></p>
    <VAlert v-if="errors.interests" type="error" variant="tonal" class="mb-3">{{ errors.interests }}</VAlert>

    <VExpansionPanels v-model="openSections" multiple variant="accordion" class="mb-4">
      <div v-for="section in sections" :key="section.name" class="survey-section">
        <VExpansionPanel :value="section.name" :title="t(section.title)">
          <template #text>
            <p v-if="section.help" v-html="t(section.help)"></p>
            <template v-else>
              <p class="font-weight-bold">{{ t("entry.use_these_questions") }}</p>
              <ul class="ml-6 mb-3">
                <li v-for="question in section.questions" :key="question">{{ t(question) }}</li>
              </ul>
              <p><strong>{{ t(section.examplesTitle) }}</strong> {{ t(section.examples) }}</p>
            </template>
          </template>
        </VExpansionPanel>
        <VTextarea
          v-model="answers[section.name]"
          :aria-label="t(section.title)"
          :placeholder="t(section.placeholder)"
          :error-messages="errors[section.name]"
          maxlength="700"
          rows="3"
          @focus="openSection(section.name)"
        />
      </div>
    </VExpansionPanels>

    <template v-if="drive?.custom_question">
      <p class="font-weight-bold mb-2">{{ drive.custom_question }}</p>
      <VTextarea
        v-model="answers.custom_response"
        :aria-label="drive.custom_question"
        :placeholder="t('entry.custom_placeholder', { example: drive.custom_question_example })"
        :error-messages="errors.custom_response"
        maxlength="700"
        rows="3"
      />
    </template>
  </section>
</template>

<style scoped>
.survey-section { width: 100%; margin-bottom: 8px; }
.coi-image { max-width: 140px; }
</style>
