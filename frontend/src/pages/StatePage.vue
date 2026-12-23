<script setup>
import { onMounted } from "vue";
import { useI18n } from "vue-i18n";
import AppShell from "../components/layout/AppShell.vue";
import RedistrictingInfo from "../components/info/RedistrictingInfo.vue";

const props = defineProps({ pageData: { type: Object, required: true } });
const { t } = useI18n();
const state = props.pageData;
onMounted(() => window.mixpanel?.track("State Page Loaded", { state: state.name }));
</script>

<template>
<div class="v-container v-container--fluid dark-gray-text px-12">
  <div id="state-info-bg" class="v-row v-row--density-default row-hero my-12 pt-12 px-md-12 w-100 d-none d-lg-flex">
    <div class="v-col v-col--cols-md-3 px-6 v-col--cols-12">
      <h3 class="mb-4">Why map your community?</h3>
      <img class="state-info-img mt-4 mb-12" src="/static/img/education-1.svg" alt="Map with community selected"/>
      <p class="state-info-txt">Mapping your community and identifying its shared interests allows public officials to take your community’s concerns into account during redistricing. </p>
    </div>
    <div class="v-col v-col--cols-md-3 px-6 v-col--cols-12">
      <h3 class="mb-4">What is <br> redistricting?</h3>
      <a href="https://www.youtube.com/watch?v=vUbZoyCCR44" target="_blank"><img class="state-info-img mt-4 mb-12" src="/static/img/education-2.svg" alt="video placeholder image"/></a>
      <p class="state-info-txt">Every ten years, the United States draws new voting districts. District lines decide who votes for which representatives in local, state, and federal elections. </p>
    </div>
    <div class="v-col v-col--cols-md-3 px-6 v-col--cols-12">
      <h3 class="mb-4">What is gerrymandering?</h3>
      <img class="state-info-img mt-4 mb-12" src="/static/img/education-3.svg" alt="Districts illustration with pencil"/>
      <p class="state-info-txt">Politicians have been splitting up or packing together communities into voting districts that silence their voices. Mapping your community of interest helps fight gerrymandering.</p>
    </div>
    <div class="v-col v-col--cols-md-3 px-6 v-col--cols-12">
      <h3 class="mb-4">What is a Community of Interest?</h3>
      <p>A Community of Interest is a <b>geographic area</b> that shares cultural, historical, or economic interests. </p>
      <div class="v-row v-row--density-default mb-4">
        <div class="v-col v-col--cols-3">
          <img class="" src="/static/img/state-info-1.svg" alt="Districts illustration with pencil"/>
        </div>
        <div class="v-col v-col--cols-9">
          Your neighborhood
        </div>
      </div>
      <div class="v-row v-row--density-default my-4">
        <div class="v-col v-col--cols-3">
          <img class="" src="/static/img/state-info-2.svg" alt="Districts illustration with pencil"/>
        </div>
        <div class="v-col v-col--cols-9">
          People you want to choose representatives with
        </div>
      </div>
      <div class="v-row v-row--density-default mt-4">
        <div class="v-col v-col--cols-3">
          <img class="" src="/static/img/state-info-3.svg" alt="Districts illustration with pencil"/>
        </div>
        <div class="v-col v-col--cols-9">
          A local group connected by an interest
        </div>
      </div>
    </div>
  </div>
  <div class="v-row v-row--density-default light-blue-bg rounded d-block d-lg-none p-6">
    <div class="info-slides">
        <div class="info-slide bg-white rounded px-md-12">
          <h3 class="p-4">Why map your community?</h3>
          <img class="state-info-img mt-4 mb-12" src="/static/img/education-1.svg" alt="Map with community selected"/>
          <p class="state-info-txt w-100 px-4">Mapping your community and identifying its shared interests allows public officials to take your community’s concerns into account during redistricing. </p>
        </div>
        <div class="info-slide bg-white rounded px-md-12">
          <h3 class="p-4">What is redistricting?</h3>
          <img class="state-info-img mt-4 mb-12" src="/static/img/education-2.svg" alt="Map with community selected"/>
          <p class="state-info-txt w-100 px-4">Every ten years, the United States draws new voting districts. District lines decide who votes for which representatives in local, state, and federal elections. </p>
        </div>
        <div class="info-slide bg-white rounded px-md-12">
          <h3 class="p-4">What is gerrymandering?</h3>
          <img class="state-info-img mt-4 mb-12" src="/static/img/education-3.svg" alt="Districts illustration with pencil"/>
          <p class="state-info-txt w-100 px-4">Politicians have been splitting up or packing together communities into voting districts that silence their voices. Mapping your community of interest helps fight gerrymandering.</p>
        </div>
        <div class="info-slide bg-white rounded px-md-12">
          <h3 class="p-4">What is a Community of Interest?</h3>
          <p class="ps-4">A Community of Interest is a <b>geographic area</b> that shares cultural, historical, or economic interests. </p>
          <div class="v-row v-row--density-default mb-4 ps-4">
            <div class="v-col v-col--cols-3">
              <img class="" src="/static/img/state-info-1.svg" alt="Districts illustration with pencil"/>
            </div>
            <div class="v-col v-col--cols-9">
              Your neighborhood
            </div>
          </div>
          <div class="v-row v-row--density-default my-4 ps-4">
            <div class="v-col v-col--cols-3">
              <img class="" src="/static/img/state-info-2.svg" alt="Districts illustration with pencil"/>
            </div>
            <div class="v-col v-col--cols-9">
              People you want to choose representatives with
            </div>
          </div>
          <div class="v-row v-row--density-default mt-4 ps-4">
            <div class="v-col v-col--cols-3">
              <img class="" src="/static/img/state-info-3.svg" alt="Districts illustration with pencil"/>
            </div>
            <div class="v-col v-col--cols-9">
              A local group connected by an interest
            </div>
          </div>
        </div>
    </div>
  </div>
</div>
<div id="state-info-gradient" class="v-container v-container--fluid dark-gray-text">
  <div class="v-row v-row--density-default">
    <a class="v-btn v-btn--density-default v-btn--size-large rounded-pill mx-auto v-btn--variant-flat bg-brand btn-canvas my-12 btn-ls-md" :href="`/entry/${state.abbreviation.toLowerCase()}`" role="button">{{ t('state.next') }}</a>
  </div>
</div>
<div id="state-info-bg2" class="v-container v-container--fluid dark-gray-text px-12">
  <h1 class="text-center mb-12">Redistricting in your state:</h1>
  <div id="state-info"><AppShell><RedistrictingInfo :state-info="state" /></AppShell></div>
</div>


</template>
