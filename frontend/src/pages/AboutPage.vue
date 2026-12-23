<script setup>
import { useI18n } from "vue-i18n";

const { t } = useI18n();
</script>

<template>
<div class="v-container">
  <div class="v-row v-row--density-default">
    <div class="v-col">
    <h1 class="text-center font-weight-light mt-12">{{ t('about.about_representable') }}</h1>
    <hr class="line-break">
      <h4 class="py-12 my-12 mx-4 text-center font-weight-medium d-none d-sm-block main-display-text-all">
        <span v-html="t('about.we_want_to_give_communities_a')"></span>
      </h4>
      <h5 class="py-12 my-2 text-center font-weight-medium d-sm-none main-display-text-sm">
        <span v-html="t('about.we_want_to_give_communities_a_2')"></span>
      </h5>
    </div>
  </div>
</div>
<div class="light-blue-bg mt-12">
  <div class="v-container">
    <div class="v-row v-row--density-default py-12">
      <div class="v-col v-col--cols-lg-4 v-col--cols-sm-12 v-col--cols-md-4 text-center py-4 v-col--cols-12">
        <img class="img-fluid align-bottom" src="/static/img/redistrict-1.svg" alt="Redistricting graphic"> 
      </div>
      <div class="v-col v-col--cols-lg-8 v-col--cols-sm-12 v-col--cols-md-8 py-12 v-col--cols-12">
        <h2 class="mb-4 font-weight-light d-none d-sm-block main-display-text-all">
          <span class="d-block">{{ t('about.redistricting_is_coming') }}</span>
        </h2>
        <h3 class="mb-4 font-weight-light d-sm-none main-display-text-sm">
          <span class="d-block">{{ t('about.redistricting_is_coming') }}</span>
        </h3>
        <h3 class="font-weight-light">{{ t('about.in_2021_state_governments_will_redraw') }} </h3>
      </div>
    </div>
  </div>
</div>
<div class="v-container">
  <div class="v-row v-row--density-default">
    <div class="v-col v-col--cols-12 pt-12">
      <h2 class="font-weight-medium mb-6">{{ t('about.what_is_representable') }}</h2>
      <p class="font-weight-light mb-6">{{ t('about.representable_is_a_free_open_source') }} </p>
      <p class="font-weight-light">
        <span v-html="t('about.we_work_closely_with_organizations_to')"></span>
      </p><p class="font-weight-light text-body-small mb-12 pb-12">
        <span v-html="t('about.representable_is_built_in_partnership_with')"></span>
      </p><h2 class="font-weight-medium my-12 pt-12">{{ t('about.representable_will_help') }}</h2>
    </div>
  </div>
  <div class="v-row v-row--density-default pb-12 mb-12">
    <div class="v-col v-col--cols-sm-1 font-weight-bold display-3 blue-green-text v-col--cols-12">1.
    </div>
    <div class="v-col v-col--cols-sm-3 v-col--cols-12">
      <h4 class="font-weight-light">{{ t('about.democratize_public_testimony') }}</h4>
      <p class="font-weight-light">{{ t('about.enable_any_individual_to_submit_maps') }}</p>
    </div>
    <div class="v-col v-col--cols-sm-1 font-weight-bold display-3 blue-green-text v-col--cols-12">2.
    </div>
    <div class="v-col v-col--cols-sm-3 v-col--cols-12">
      <h4 class="font-weight-light">{{ t('about.inform_map_drawers') }}</h4>
      <p class="font-weight-light">{{ t('about.deliver_coi_data_to_map_drawers') }}</p>
    </div>
    <div class="v-col v-col--cols-sm-1 font-weight-bold display-3 blue-green-text v-col--cols-12">3.
    </div>
    <div class="v-col v-col--cols-sm-3 v-col--cols-12">
      <h4 class="font-weight-light">{{ t('about.encourage_map_analysis') }}</h4>
      <p class="font-weight-light">{{ t('about.support_journalists_and_analysts_with_data') }}</p>
    </div>
  </div>
  <br>
  <br>
</div>
<div class="blue-green-bg">
  <div class="v-container">
    <div class="v-row v-row--density-default pt-12 pb-4">
      <div class="v-col text-center">
        <h1 class="text-white pt-6">{{ t('about.how_it_works') }}</h1>
      </div>
    </div>
    <div class="v-row v-row--density-default my-4 text-white">
      <div class="v-col v-col--cols-12 v-col--sm m-4">
        <div class="v-card v-card--variant-flat border-0 bg-transparent text-center">
          <h3 class="how-it-works-title">
            {{ t('about.answer_questions') }}
          </h3>
          <img class="img-fluid small-icon m-2 how-it-works mx-auto pt-6" src="/static/img/how-it-works-1.svg" alt="question mark in circle">
          <div class="v-card-text text-center d-flex flex-column align-center">
            <p>
              {{ t('about.thought_provoking_questions_built_based_on') }}
            </p>
          </div>
        </div>
      </div>
      <div class="v-col v-col--cols-12 v-col--sm m-4">
        <div class="v-card v-card--variant-flat border-0 bg-transparent text-center">
          <h3 class="how-it-works-title">
            {{ t('about.draw_a_community_map') }}
          </h3>
          <img class="img-fluid small-icon m-2 how-it-works mx-auto pt-6" src="/static/img/how-it-works-2.svg" alt="map drawing and cursor">
          <div class="v-card-text text-center flex-column align-center">
            <p class="">
              {{ t('about.use_landmarks_zoom_and_navigation_for') }}
            </p>
          </div>
        </div>
      </div>
      <div class="v-col v-col--cols-12 v-col--sm m-4 pb-4">
        <div class="v-card v-card--variant-flat border-0 bg-transparent text-center">
          <h3 class="how-it-works-title">
            {{ t('about.visualize_and_export') }}
          </h3>
          <img class="img-fluid small-icon m-2 how-it-works mx-auto pt-6" src="/static/img/how-it-works-3.svg" alt="export icon">
          <div class="v-card-text text-center flex-column align-center">
            <p class="">
              {{ t('about.export_as_geojson_or_pdf_file') }}
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>
<div class="v-container">
  <div class="v-row v-row--density-default">
    <div class="v-col text-center">
      <h2 class="text-center font-weight-light mt-12">{{ t('about.our_team') }}</h2>
      <hr class="line-break">
      <div class="text-body-large py-6">
        <p class="p1 text-center"><strong>Kyle Barnes</strong> • {{ t('about.executive_director') }} </p>
        <p class="p1 text-center"><strong>Michaela Daniel</strong> • {{ t('about.director_of_outreach_and_partnerships') }}</p>
        <p class="p1 text-center"><strong>Olivia Kusio</strong> • {{ t('about.head_of_design') }}</p>
        <p class="p1 text-center"><strong>Anna Eaton</strong> • {{ t('about.head_of_engineering') }}</p>
        <p class="p1 text-center"><strong>Kai Tsurumaki</strong> • {{ t('about.media_and_communications_coordinator') }}</p>
      </div>
      <h2 class="text-center font-weight-light mt-12">{{ t('about.our_founding_team') }}</h2>
      <hr class="line-break">
      <div class="text-body-large py-6">
        <p class="text-body-small text-center">{{ t('about.representable_began_in_february_2019_as') }}</p>
        <p class="p1 text-center"><strong>Somya Arora</strong> • {{ t('about.engineering_full_stack') }}</p>
        <p class="p1 text-center"><strong>Kyle Barnes</strong> • {{ t('about.engineering_mapping') }} </p>
        <p class="p1 text-center"><strong>Preeti Iyer</strong> • {{ t('about.outreach_content_engineering') }}</p>
        <p class="p1 text-center"><strong>Lauren Johnston</strong> • {{ t('about.engineering_full_stack') }}</p>
        <p class="p1 text-center"><strong>Theodor Marcu</strong> • {{ t('about.engineering_product') }}</p>
      </div>
    </div>
  </div>
</div>
</template>
