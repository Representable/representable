<script setup>
import { onMounted } from "vue";
import { useI18n } from "vue-i18n";

const { t } = useI18n();

const trackGetStarted = () => window.mixpanel?.track("Get Started Pressed");
onMounted(() => window.mixpanel?.track("Front Page Loaded"));
</script>

<template>
<div id="home-bg" class="v-container v-container--fluid">
  <div class="v-row v-row--density-default row-hero row-eq-height mt-sm-6 mx-0">
    <div class="v-col v-col--cols-12 mobile-padding-x mobile-padding-top text-center">
      <img class="w-62 align-bottom" src="/static/img/home-people.svg" alt="people together holding shapes"> 
      <div class="text-center">
        <span id="home-mapping-am" class="d-block font-large-mobile font-weight-bold dark-blue-text">{{ t('home.mapping_america') }}</span>
        <span class="d-block heading-1 btn-ls-md font-weight-light font-medium-mobile dark-blue-text"><span v-html="t('home.one_community_at_a_time')"></span></span>
      </div>
    </div>
  </div>
  <div class="v-row v-row--density-default row-hero row-eq-height my-auto mx-0">
    <div class="v-col v-col--cols-12 text-center my-auto pt-4">
      <a id="get-started-btn" @click="trackGetStarted" class="v-btn v-btn--density-default v-btn--size-large rounded-pill text-center font-medium-mobile v-btn--variant-flat bg-brand py-4 font-weight-bold btn-ls-lg" href="/state_selection/"  role="button">{{ t('home.get_started') }}</a>
    </div>
  </div>
  <div class="v-row v-row--density-default">
    <h4 class="mx-auto gray-text my-2">-OR-</h4>
  </div>
  <div class="v-row v-row--density-default row-hero row-eq-height my-auto mx-0">
    <div class="v-col d-none d-md-block v-col--cols-12 v-col--cols-md-3"></div>
    <div class="v-col d-none d-md-block v-col--cols-12 v-col--cols-md-6 text-center">
      <a class="v-btn v-btn--density-default v-btn--size-default rounded-pill font-medium-mobile v-btn--variant-outlined text-grey-darken-2 py-2 btn-ls-md mb-12 me-2 mt-2 border-solid" style="border-radius: 0;" href="/state_selection/map"  role="button">{{ t('home.view_export_maps') }}</a>
      <a class="v-btn v-btn--density-default v-btn--size-default rounded-pill font-medium-mobile v-btn--variant-outlined text-grey-darken-2 py-2 btn-ls-md mb-12 mt-2 border-solid" style="border-radius: 0;" href="/partners/welcome/"  role="button">{{ t('home.join_as_an_org') }}</a>
    </div>
    <div class="v-col d-block d-md-none v-col--cols-12 v-col--cols-md-6 text-center">
      <a class="v-btn v-btn--density-default v-btn--size-default rounded-pill font-medium-mobile v-btn--variant-outlined text-grey-darken-2 py-2 btn-ls-md my-2 border-solid" style="border-radius: 0;" href="/state_selection/map"  role="button">{{ t('home.view_export_maps') }}</a>
    </div>
    <div class="v-col d-block d-md-none v-col--cols-12 v-col--cols-md-6 text-center">
      <a class="v-btn v-btn--density-default v-btn--size-default rounded-pill font-medium-mobile v-btn--variant-outlined text-grey-darken-2 py-2 btn-ls-md my-2 border-solid" style="border-radius: 0;" href="/partners/welcome/"  role="button">{{ t('home.join_as_an_org') }}</a>
    </div>
    <div class="v-col d-none d-md-block v-col--cols-12 v-col--cols-md-3"></div>
  </div>
</div>
  <div class="v-container v-container--fluid bg-white">
    <div class="v-container mb-12">
      <div class="v-row v-row--density-compact gray-text pt-12 px-md-12 mt-12">
        <div class="v-col v-col--cols-2">
          <img class="img-fluid m-2 w-100 mx-auto mb-md-6 pt-4 pt-md-0" src="/static/img/home-shapes-1.svg" alt="two light shapes">
        </div>
        <div class="v-col v-col--cols-4 my-auto">
          <h1 class="font-medium-mobile font-weight-bold"><div v-html="t('home.describe_your_community')"></div></h1>
          <h3 class="font-small-mobile font-weight-light">{{ t('home.by_identifying_shared_interests_and_community') }}</h3>
        </div>
        <div class="v-col v-col--cols-2">
          <img class="img-fluid m-2 w-100 mx-auto mb-md-6 pt-4 pt-md-0" src="/static/img/home-shapes-3.svg" alt="two light shapes">
        </div>
        <div class="v-col v-col--cols-4 my-auto">
          <h1 class="font-medium-mobile font-weight-bold"><div v-html="t('home.draw_a_community_map')"></div></h1>
          <h3 class="font-small-mobile font-weight-light">{{ t('home.by_choosing_units_that_make_up') }}</h3>
        </div>
      </div>
      <div class="v-row v-row--density-compact gray-text pb-md-12">
        <div class="v-col v-col--cols-3"></div>
        <div class="v-col v-col--cols-2">
          <img class="img-fluid m-2 w-100 mx-auto mb-md-6 pt-4 pt-md-0" src="/static/img/home-shapes-2.svg" alt="two light shapes">
        </div>
        <div class="v-col v-col--cols-4 my-auto">
          <h1 class="font-medium-mobile font-weight-bold"><div v-html="t('home.share_your_map')"></div></h1>
          <h3 class="font-small-mobile font-weight-light">{{ t('home.as_public_input_for_map_makers') }}</h3>
        </div>
        <div class="v-col v-col--cols-3"></div>
      </div>
    </div>
  </div>
  <div class="v-row v-row--density-default state-maps-bg d-none d-md-block m-0">
    <div class="v-container">
      <div class="v-row v-row--density-default">
        <div class="v-col v-col--cols-1"></div>
        <div class="v-col v-col--cols-6 my-auto gray-text py-12">
          <h2 class="mb-4 font-weight-bold mt-6 mt-lg-2">We are mapping America.</h2>
          <h4>Check out the communities drawn in your state.</h4>
          <a class="v-btn v-btn--density-default v-btn--size-default rounded-pill font-weight-bold v-btn--variant-outlined text-brand mt-4 btn-ls-md border-solid px-6 py-2 mb-6" href="/state_selection/map">
              {{ t('home.view_communities') }}
          </a>
        </div>
        <div class="v-col v-col--cols-5">
        </div>
      </div>
    </div>
  </div>
  <div class="v-container state-maps-bg d-block d-md-none mt-6">
    <div class="v-row v-row--density-default">
      <h2 class="mb-4 font-weight-bold mt-6 mt-lg-2 mx-auto">We are mapping America.</h2>
      <h5 class="mx-12 px-6 text-center">Check out the communities drawn in your state.</h5>
      <a class="v-btn v-btn--density-default v-btn--size-default rounded-pill mx-auto v-btn--variant-outlined text-brand font-weight-bold mt-4 btn-ls-md border-solid px-6 py-2 mb-6 mb-lg-2" href="/state_selection/map">
          {{ t('home.view_communities') }}
      </a>
    </div>
  </div>
  <div class="v-container">
    <div class="v-container">
      <div class="v-row v-row--density-default my-12 d-none d-md-flex">
        <div class="v-col v-col--cols-md-3 v-col--cols-12">
          <img class="img-fluid m-2 w-25 w-sm-100 mx-auto mb-md-6" src="/static/img/home-shapes-4.svg" alt="two light shapes">
        </div>
        <div class="v-col v-col--cols-md-6 gray-text px-4 v-col--cols-12">
          <img class="mx-auto d-block w-21 py-12" src="/static/img/logo-gradient.svg" alt="representable logo - continental USA made of blocks"> 
          <h5 class="pt-4 font-medium-mobile font-weight-light"><span v-html="t('home.our_mission_is_to_give_communities')"></span></h5>
          <h5 class="py-6 font-weight-light font-small-mobile mb-0"><div v-html="t('home.gerrymandering_is_threatening_democracy_politicians_have')"></div></h5>
          <div class="text-center">
            <a class="v-btn v-btn--density-default v-btn--size-default rounded-pill v-btn--variant-outlined text-brand mt-4 btn-ls-md border-solid px-4 mb-6 mb-lg-2" href="/resources/">
                {{ t('home.learn_more') }}
            </a>
          </div>
        </div>
        <div class="v-col v-col--cols-md-3 v-col--cols-12">
          <img class="img-fluid m-2 w-25 w-sm-100 mx-auto mb-md-6" src="/static/img/home-shapes-5.svg" alt="two light shapes">
        </div>
      </div>
      <div class="v-row v-row--density-default my-12 d-flex d-md-none">
        <div class="v-col v-col--cols-4">
          <img class="img-fluid m-2 w-100 mx-auto mb-md-6" src="/static/img/home-shapes-4.svg" alt="two light shapes">
        </div>
        <div class="v-col v-col--cols-4">
          <img class="mx-auto d-block w-100 py-12" src="/static/img/logo-gradient.svg" alt="representable logo - continental USA made of blocks"> 
        </div>
        <div class="v-col v-col--cols-4">
          <img class="img-fluid m-2 w-100 mx-auto mb-md-6" src="/static/img/home-shapes-5.svg" alt="two light shapes">
        </div>
      </div>
      <div class="v-row v-row--density-default my-12 d-flex d-md-none">
        <div class="v-col gray-text px-4">
          <h5 class="pt-4 font-medium-mobile font-weight-light"><span v-html="t('home.our_mission_is_to_give_communities')"></span></h5>
          <h5 class="py-6 font-weight-light font-small-mobile mb-0"><div v-html="t('home.gerrymandering_is_threatening_democracy_politicians_have')"></div></h5>
          <div class="text-center">
            <a class="v-btn v-btn--density-default v-btn--size-default rounded-pill v-btn--variant-outlined text-brand mt-4 btn-ls-md border-solid px-4 mb-6 mb-lg-2" href="/resources/">
                {{ t('home.learn_more') }}
            </a>
          </div>
        </div>
      </div>
      <div class="v-row v-row--density-default mt-12 mx-md-12 pb-12 px-12">
        <div class="v-col v-col--cols-md-4 v-col--cols-12"></div>
        <div class="v-col v-col--cols-md-1 text-center py-2 py-md-0 v-col--cols-12">
          <a href="https://www.facebook.com/Representable.org/" target="_blank"><img class="social-media-logo mx-auto w-md-100 w-lg-75 w-10" src="/static/img/facebook-gray-logo.svg" alt="Representable's Facebook page linked from Facebook logo"></a>
        </div>
        <div class="v-col v-col--cols-md-1 text-center py-2 py-md-0 v-col--cols-12">
          <a href="https://www.instagram.com/representable_org/" target="_blank"><img class="social-media-logo mx-auto w-md-100 w-lg-75 w-10" src="/static/img/ig-gray-logo.svg" alt="Representable's Instagram page linked from Instagram logo"></a>
        </div>
        <div class="v-col v-col--cols-md-1 text-center py-2 py-md-0 v-col--cols-12">
          <a href="https://twitter.com/representable_" target="_blank"><img class="social-media-logo mx-auto w-md-100 w-lg-75 w-10" src="/static/img/twitter-gray-logo.svg" alt="Representable's Twitter page linked from Twitter logo"></a>
        </div>
        <div class="v-col v-col--cols-md-1 text-center py-2 py-md-0 v-col--cols-12">
          <a href="https://www.youtube.com/channel/UCxDe9nogUoC37lAGfoC5ZRw" target="_blank"><img class="social-media-logo mx-auto w-md-100 w-lg-75 w-10" src="/static/img/yt-gray-logo.svg" alt="Representable's Youtube page linked from Youtube logo"></a>
        </div>
        <div class="v-col v-col--cols-md-4 v-col--cols-12"></div>
        <div class="text-center mx-auto mt-12">
          <a id="get-started-btn" class="v-btn v-btn--density-default v-btn--size-large rounded-pill text-center font-medium-mobile v-btn--variant-outlined text-brand py-4 btn-ls-lg mb-12 mt-2 border-solid" style="border-radius: 0;" href="/state_selection/"  role="button">{{ t('home.get_started') }}</a>
        </div>
      </div>
    </div>
  </div>
  <div class="v-row v-row--density-default w-100 m-0 light-blue-bg text-center">
    <div class="v-container">
      <div class="v-row v-row--density-default pt-6">
        <div class="v-col v-col--cols-md-3 v-col--cols-12"></div>
        <div class="v-col v-col--cols-md-6 text-center v-col--cols-12">
          <h3 class="font-medium-mobile btn-ls-lg pt-6 font-weight-bold">OUR PARTNERS</h3>
          <img class="img-fluid m-2 mx-auto mb-md-6" src="/static/img/partner-logos.png" alt="logos of organizations that partner with representable">
        </div>
        <div class="v-col v-col--cols-md-3 v-col--cols-12"></div>
      </div>
    </div>
  </div>
  <div class="v-container">
    <div class="v-row v-row--density-default pt-12">
      <img class="w-62 mt-2 mx-auto mb-0" src="/static/img/home-hands.svg" alt="hands holding shapes">
    </div>
  </div>
</template>
