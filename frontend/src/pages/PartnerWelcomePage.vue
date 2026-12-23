<script setup>
import { useI18n } from "vue-i18n";

const { t } = useI18n();
</script>

<template>
<div class="v-container">
  <div class="v-row v-row--density-default">
    <div class="v-col v-col--cols-12 v-col--cols-lg-7">
      <h4 class="font-weight-light">{{ t('partner_welcome.join_the_national_representable_community') }}</h4>
      <p class="font-weight-light">
        {{ t('partner_welcome.representable_is_growing_a_redistricting_community') }} 
      </p>
      <h5 class="font-weight-light">{{ t('partner_welcome.how_to_use_representable_as_an') }}</h5>
      <p class="font-weight-light">
        {{ t('partner_welcome.check_out_our_demo_to_see') }} 
      </p>
      <a class="no-underline-link" style="font-size: 20px;" target="_blank" href="https://www.youtube.com/watch?v=IOudTjAZeWU&ab_channel=Representable">Watch our demo <i class="fas fa-arrow-circle-right"></i></a>
    </div>
    <div class="v-col v-col--cols-lg-5 d-none d-lg-block v-col--cols-12">
      <img src="/static/img/network.svg" alt="network of Representable organizations picture">
    </div>
    <div class="v-col v-col--cols-12 mt-12 font-weight-light">
      <div class="v-row v-row--density-default">
        <div class="v-col v-col--cols-12 v-col--cols-xl-6 order-1 order-xl-0">
          <div class="v-card v-card--variant-flat elevation-1">
            <div class="v-card-text py-md-6 px-md-12">
              <h5 class="text-center font-weight-light text-359DFB mb-6">{{ t('partner_welcome.join_representable_as_an_organization') }}</h5>
              <p class="mb-6">
                {{ t('partner_welcome.as_the_leader_of_an_organization') }}
              </p>
              <div class="text-center">
                <a class="v-btn v-btn--density-default v-btn--size-large rounded-pill v-btn--variant-outlined text-brand d-none d-md-inline-block" href="/dashboard/partners/create/" role="button">{{ t('partner_welcome.create_organization') }}</a>
                <a class="v-btn v-btn--density-default v-btn--size-default rounded-pill v-btn--variant-outlined text-brand d-md-none" href="/dashboard/partners/create/" role="button">{{ t('partner_welcome.create_organization') }}</a>
              </div>
            </div>
          </div>
        </div>
        <div class="v-col v-col--cols-xl-1 v-col--cols-12"></div>
        <div class="v-col v-col--cols-12 v-col--cols-xl-5 ps-6 ps-xl-0 mb-12 mb-xl-0 order-0 order-xl-1">
          <div class="v-row v-row--density-default mb-4 mb-md-0">
            <div class="v-col v-col--cols-2 v-col--cols-md-1 p-0">
              <div class="circle-xs bg-2A94F4">1</div>
            </div>
            <div class="v-col v-col--cols-10 v-col--cols-md-11 p-0">
              <h5 class="font-weight-light">{{ t('partner_welcome.create_an_organization') }}</h5>
              <p class="d-none d-md-block">{{ t('partner_welcome.include_a_brief_description_link_and') }}</p>
            </div>
          </div>
          <div class="v-row v-row--density-default mb-4 mb-md-0">
            <div class="v-col v-col--cols-2 v-col--cols-md-1 p-0">
              <div class="circle-xs bg-2A94F4">2</div>
            </div>
            <div class="v-col v-col--cols-10 v-col--cols-md-11 p-0">
              <h5 class="font-weight-light">{{ t('partner_welcome.start_a_community_mapping_drive') }}</h5>
              <p class="d-none d-md-block">{{ t('partner_welcome.create_a_community_mapping_drive_via') }}</p>
            </div>
          </div>
          <div class="v-row v-row--density-default mb-4 mb-md-0">
            <div class="v-col v-col--cols-2 v-col--cols-md-1 p-0">
              <div class="circle-xs bg-2A94F4">3</div>
            </div>
            <div class="v-col v-col--cols-10 v-col--cols-md-11 p-0">
              <h5 class="font-weight-light">{{ t('partner_welcome.collect_community_maps') }}</h5>
              <p class="d-none d-md-block">{{ t('partner_welcome.share_the_link_to_your_community') }}</p>
            </div>
          </div>
          <div class="v-row v-row--density-default mb-4 mb-md-0">
            <div class="v-col v-col--cols-2 v-col--cols-md-1 p-0">
              <div class="circle-xs bg-2A94F4">4</div>
            </div>
            <div class="v-col v-col--cols-10 v-col--cols-md-11 p-0">
              <h5 class="font-weight-light">{{ t('partner_welcome.visualize_and_export_community_maps') }}</h5>
              <p class="d-none d-md-block">{{ t('partner_welcome.view_a_map_of_all_submitted') }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
  
</div>
</template>
