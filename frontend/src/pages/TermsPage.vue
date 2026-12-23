<script setup>
import { useI18n } from "vue-i18n";

const { t } = useI18n();
</script>

<template>
<div class="v-container">
<h1 class="text-center font-weight-light my-1">{{ t('terms.terms') }}</h1>
<hr class="line-break">
<h3>{{ t('terms.1_terms') }}</h3>
      <p><span v-html="t('terms.by_accessing_the_website_at_http')"></span></p>
      <h3>{{ t('terms.2_use_license') }}</h3>
      <ol type="a">
        <div v-html="t('terms.permission_is_granted_to_temporarily_download')"></div>
        <li>
        {{ t('terms.this_license_shall_automatically_terminate_if') }}
        </li>
      </ol>
      <h3>{{ t('terms.3_disclaimer') }}</h3>
      <ol type="a">
        <li>
        {{ t('terms.the_materials_on_representables_website_are') }}
        </li>
        <li>
        {{ t('terms.further_representable_does_not_warrant_or') }}
        </li>
      </ol>
      <h3>{{ t('terms.4_limitations') }}</h3>
      <p>
      {{ t('terms.in_no_event_shall_representable_or') }}
      </p>
      <h3>{{ t('terms.5_accuracy_of_materials') }}</h3>
      <p>
      {{ t('terms.the_materials_appearing_on_representables_website') }}
      </p>
      <h3>{{ t('terms.6_links') }}</h3>
      <p>{{ t('terms.representable_has_not_reviewed_all_of') }}</p>
      <h3>{{ t('terms.7_modifications') }}</h3>
      <p>{{ t('terms.representable_may_revise_these_terms_of') }}</p>
      <h3>{{ t('terms.8_governing_law') }}</h3>
      <p>{{ t('terms.these_terms_and_conditions_are_governed') }}</p>
</div>
</template>
