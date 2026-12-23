<script setup>
import { useI18n } from "vue-i18n";
import { VAutocomplete } from "vuetify/components/VAutocomplete";
import { VChip } from "vuetify/components/VChip";
import { VTextField } from "vuetify/components/VTextField";

const MAXIMUM_TOPICS = 5;

const props = defineProps({
  answers: { type: Object, required: true },
  errors: { type: Object, required: true },
  allTopics: { type: Array, required: true },
  popularTopics: { type: Array, required: true },
});

const { t } = useI18n();

/** Every word typed has to start a word of the topic. */
const matchesTopic = (topic, query) => {
  const topicWords = topic.toLowerCase().split(/\s+/);
  return query.toLowerCase().split(/\s+/).every((typed) => topicWords.some((word) => word.startsWith(typed)));
};

const toggleTopic = (topic) => {
  const { tags } = props.answers;
  if (tags.includes(topic)) tags.splice(tags.indexOf(topic), 1);
  else if (tags.length < MAXIMUM_TOPICS) tags.push(topic);
};
</script>

<template>
  <section>
    <img src="/static/img/community-name-page.svg" alt="" class="name-image" />
    <h2 class="text-center mb-2">{{ t("entry.name_your_community") }}</h2>
    <p class="mb-6 text-center"><strong>{{ t("entry.examples") }}:</strong> {{ t("entry.name_examples") }}</p>
    <VTextField
      v-model="answers.entry_name"
      :label="t('entry.community_name_label')"
      :placeholder="t('entry.name_placeholder')"
      :error-messages="errors.entry_name"
      maxlength="100"
    />
    <p class="font-weight-bold mt-4">{{ t("entry.topics_title") }}</p>
    <p class="text-medium-emphasis mb-3">{{ t("entry.topics_help") }}</p>
    <div class="d-flex flex-wrap ga-2 mb-4">
      <VChip
        v-for="topic in popularTopics"
        :key="topic"
        color="brand"
        :variant="answers.tags.includes(topic) ? 'flat' : 'outlined'"
        :aria-pressed="answers.tags.includes(topic)"
        @click="toggleTopic(topic)"
      >{{ topic }}</VChip>
    </div>
    <VAutocomplete
      :model-value="answers.tags"
      :items="allTopics"
      :label="t('entry.topics_label')"
      :custom-filter="matchesTopic"
      :error-messages="errors.tags"
      multiple
      chips
      closable-chips
      @update:model-value="(chosen) => (answers.tags = chosen.slice(0, MAXIMUM_TOPICS))"
    />
    <p class="text-small"><strong>{{ t("entry.dont_see_topic") }}</strong> <span v-html="t('entry.topic_request')"></span></p>
  </section>
</template>

<style scoped>
.name-image { display: block; max-width: 220px; margin: 0 auto 16px; }
</style>
