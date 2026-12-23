<script setup>
import { ref } from "vue";
import { useI18n } from "vue-i18n";
import { VBtn } from "vuetify/components/VBtn";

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
  <div>
    <div v-if="isExpanded" class="text-body-2">
      <slot />
      <template v-for="[answerKey, iconClass] in ANSWERS" :key="answerKey">
        <div v-if="community[answerKey]" class="mt-2">
          <b><i class="fas" :class="iconClass"></i> {{ t(answerKey) }}</b>
          <div class="text-medium-emphasis user-text">{{ community[answerKey] }}</div>
        </div>
      </template>
    </div>
    <VBtn variant="text" size="small" class="px-0" @click.stop="isExpanded = !isExpanded">
      {{ t(isExpanded ? "show_less" : "show_more") }}
    </VBtn>
  </div>
</template>
