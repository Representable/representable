<script setup>
import { useI18n } from "vue-i18n";

const props = defineProps({ pageData: { type: Object, required: true } });
const { t } = useI18n();
// empty unless the address names a state
const state = props.pageData.name ? props.pageData : null;
const stateAbbreviation = state?.abbreviation.toLowerCase() ?? "";
// "states" and "statesDatabase" are globals from states.js
const stateOptions = states.map((code) => ({ code, name: statesDatabase[code.toUpperCase()] }));
const openState = (code) => {
  window.location.href = `/resources/${code}/`;
};
</script>

<template>
<div class="v-container v-container--fluid content-blue-bg">
  <div class="v-row v-row--density-default mx-lg-12 px-lg-12">
    <div class="v-col mx-lg-12 px-lg-12">
      <div class="v-row v-row--density-default light-blue-bg mx-lg-6 px-lg-12">
        <div class="v-col v-col--cols-12">
          <div class="heading-1 my-6 ms-4">{{ t("resources.resources") }} in:
            <select :value="stateAbbreviation" class="state-select-resources" aria-label="State" @change="openState($event.target.value)">
              <option label="" value=""></option>
              <option v-for="option in stateOptions" :key="option.code" :value="option.code">{{ option.name }}</option>
            </select>
          </div>
        </div>
      </div>
      <div v-if="state" class="mb-4 white-bg mx-lg-12">
        <div class="v-row v-row--density-default mb-4 pb-6">
          <div class="v-col v-col--cols-10 mx-auto">
            <h6 class="mb-4 mt-12"><b>{{ t("resources.how_redistricting_works") }} {{ state.name }}?</b></h6>
            <div class="mb-4" v-html="state.content_news"></div>
            <h6 class="mb-4"><b>{{ state.name }}'s {{ t("resources.redistricting_criteria") }}</b></h6>
            <div class="mb-4" v-html="state.content_criteria"></div>
            <h6 class="mb-4"><b>{{ t("resources.communities_of_interest_in") }} {{ state.name }}</b></h6>
            <div class="mb-4" v-html="state.content_coi"></div>
          </div>
        </div>
      </div>
      <div class="mb-4 mt-12 white-bg mx-lg-12">
          <div class="v-row v-row--density-default">
            <div class="v-col v-col--cols-1"></div>
            <div class="v-col v-col--cols-10 mt-4 white-bg">
              <h6 class="mb-4"><b>{{ t('resources.educational_video') }}</b></h6>
              <div class="v-row v-row--density-default">
                <div class="v-col v-col--cols-md-6 v-col--cols-12">
                  <iframe width="80%" height="148" src="https://www.youtube.com/embed/vUbZoyCCR44" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>
                </div>
                <div class="v-col v-col--cols-md-6 mt-4 mt-md-0 v-col--cols-12">
                  {{ t('resources.this_video_is_a_text_based') }}
                </div>
              </div>
            </div>
            <div class="v-col v-col--cols-1"></div>
          </div>
          <div class="v-row v-row--density-default">
            <div class="v-col v-col--cols-1"></div>
            <div class="v-col v-col--cols-10 mt-4 white-bg">
              <h6 class="mb-4"><b>{{ t('resources.demo_videos') }}</b></h6>
              <div class="v-row v-row--density-default">
                <div class="v-col v-col--cols-md-6 v-col--cols-12">
                  <iframe width="80%" height="148" src="https://www.youtube.com/embed/NLNMYZOxaoU" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>
                </div>
                <div class="v-col v-col--cols-md-6 mt-4 mt-md-0 v-col--cols-12">
                  {{ t('resources.these_video_walkthroughs_are_key_to') }}
                </div>
                </div>
            </div>
            <div class="v-col v-col--cols-1"></div>
          </div>
          <div class="v-row v-row--density-default">
            <div class="v-col v-col--cols-1"></div>
            <div class="v-col v-col--cols-10 mt-4 white-bg">
              <h6 class="mb-4"><b>{{ t('resources.one_pager') }}</b></h6>
              <div class="v-row v-row--density-default">
                <div class="v-col v-col--cols-md-6 v-col--cols-12">
                  <img height="196" src="/static/img/one-pager.png" alt="representable infographic preview">
                </div>
                <div class="v-col v-col--cols-md-6 mt-4 mt-md-0 v-col--cols-12">
                  {{ t('resources.this_infographic_provides_a_short_overview') }}
                  <br><a target="_blank" class="v-btn v-btn--density-default v-btn--size-default rounded-pill v-btn--variant-outlined text-brand px-6 my-6" href="/static/img/Representable-Infographic.pdf">
                      {{ t('resources.view_download') }}
                  </a>
                </div>
              </div>
            </div>
            <div class="v-col v-col--cols-1"></div>
          </div>
          <div class="v-row v-row--density-default">
            <div class="v-col v-col--cols-1"></div>
            <div class="v-col v-col--cols-10 mt-4 white-bg">
              <h6 class="mb-4"><b>{{ t('resources.organization_guide') }}</b></h6>
              <div class="v-row v-row--density-default">
                <div class="v-col v-col--cols-md-6 v-col--cols-12">
                  <img width="100%" src="/static/img/org-guide.png" alt="representable organization guide preview">
                </div>
                <div class="v-col v-col--cols-md-6 mt-4 mt-md-0 v-col--cols-12">
                  {{ t('resources.this_guide_is_the_primary_reference') }}
                  <br><a target="_blank" class="v-btn v-btn--density-default v-btn--size-default rounded-pill v-btn--variant-outlined text-brand px-6 my-6" href="https://docs.google.com/document/d/19IyZA1XFp0A__kv65onPS8zkggX_nAl-WvtyItJGLpQ/edit?usp=sharing">
                      {{ t('resources.read_more') }}
                  </a>
                </div>
              </div>
            </div>
            <div class="v-col v-col--cols-1"></div>
          </div>
          <div class="v-row v-row--density-default">
            <div class="v-col v-col--cols-1"></div>
            <div class="v-col v-col--cols-10 mt-4 white-bg">
              <h6 class="mb-4"><b>{{ t('resources.community_mapping_event_powerpoint') }}</b></h6>
              <div class="v-row v-row--density-default">
                <div class="v-col v-col--cols-md-6 v-col--cols-12">
                  <img width="100%" src="/static/img/webinar-deck.png" alt="representable webinar deck preview">
                </div>
                <div class="v-col v-col--cols-md-6 mt-4 mt-md-0 v-col--cols-12">
                  {{ t('resources.this_powerpoint_can_be_used_to') }}
                  <br><a target="_blank" class="v-btn v-btn--density-default v-btn--size-default rounded-pill v-btn--variant-outlined text-brand px-6 my-6" href="https://drive.google.com/file/d/1iN5m7e9LwhitkiLyogWRU5G7t9Y1_cA6/view?usp=sharing">
                      {{ t('resources.download') }}
                  </a>
                </div>
              </div>
            </div>
            <div class="v-col v-col--cols-1"></div>
          </div>
          <div class="v-row v-row--density-default">
            <div class="v-col v-col--cols-1"></div>
            <div class="v-col v-col--cols-10">
              <div class="heading-3 my-6">{{ t('resources.additional_resources') }}</div>
              <h6><b>{{ t('resources.princeton_gerrymandering_project') }}  </b><a class="font-weight-light" href="https://gerrymander.princeton.edu/">https://gerrymander.princeton.edu/</a></h6>
              {{ t('resources.through_nonpartisan_analysis_the_princeton_gerrymandering') }}
              <br><br>
              <h6><b>{{ t('resources.geocivics_redistricting_materials') }}  </b><a class="font-weight-light" href="https://geocivics.uccs.edu/">https://geocivics.uccs.edu/</a></h6>
              {{ t('resources.geocivics_provides_a_suite_of_state') }}
              <br><br><br>
            </div>
            <div class="v-col v-col--cols-1"></div>
          </div>
      </div>
    </div>
  </div>
</div>
</template>
