<script setup>
import { useI18n } from "vue-i18n";

const { t } = useI18n();
</script>

<template>
<div class="v-container">
<h1 class="text-center font-weight-light my-1">{{ t('privacy.privacy') }}</h1>
<hr class="line-break">
<div v-html="t('privacy.your_privacy_is_our_highest_priority')"></div>
</div>
</template>
