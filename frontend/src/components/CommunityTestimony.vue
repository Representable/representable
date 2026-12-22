<script setup>
import { ref } from "vue";
import { useI18n } from "vue-i18n";

defineProps({
  community: { type: Object, required: true },
});

const { t } = useI18n();
const ANSWERS = [
  ["cultural_interests", "fa-palette"],
  ["comm_activities", "fa-hiking"],
  ["economic_interests", "fa-comments-dollar"],
  ["other_considerations", "fa-users"],
];
const isExpanded = ref(false);
</script>

<template>
  <span class="font-weight-light comm-content" :class="{ show: isExpanded }">
    <span class="more-content">
      <slot />
      <template v-for="[answerKey, iconClass] in ANSWERS" :key="answerKey">
        <template v-if="community[answerKey]">
          <b><i class="fas" :class="iconClass"></i> {{ t(answerKey) }}</b><br />
          <span class="text-muted small">{{ community[answerKey] }}</span>
          <br />
        </template>
      </template>
    </span>
    <u>
      <a class="small read-more small-link" role="button" @click.stop="isExpanded = !isExpanded">
        {{ t(isExpanded ? 'show_less' : 'show_more') }}
      </a>
    </u>
  </span>
</template>
