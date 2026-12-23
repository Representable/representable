<script setup>
/* Some answers carry links and formatting from the translation files, hence v-html. */
import { useI18n } from "vue-i18n";

const { t } = useI18n();
</script>

<template>
<div class="v-container v-container--fluid content-blue-bg">
  <div class="v-row v-row--density-compact mx-lg-12 px-lg-12">
    <div class="v-col mx-lg-12 px-lg-12">
      <div class="v-row v-row--density-compact mx-lg-12 px-lg-12">
        <div class="v-col v-col--cols-12">
          <h1>FAQs</h1>
          <p class="text-medium-emphasis">{{ t('faq.check_out_our_most_frequently_asked') }}</p>
        </div>
        <h3 class="blue-text ms-4 mt-4">{{ t('faq.for_community_members') }}</h3>
        <div class="v-col v-col--cols-12 my-2 light-blue-bg">
          <details class="faq">
            <summary><h6>{{ t('faq.what_are_the_units_used_to') }}<i class="fas fa-angle-down ps-4"></i></h6></summary>
            <div class="ms-lg-12">
                  <p class="collapse-in mb-lg-6 mt-lg-2">{{ t('faq.the_units_are_census_block_groups') }}</p>
            </div>
          </details>
        </div>
        <div class="v-col v-col--cols-12 my-2 light-blue-bg">
          <details class="faq">
            <summary><h6>{{ t('faq.can_users_access_this_website_on') }}<i class="fas fa-angle-down ps-4"></i></h6></summary>
            <div class="ms-lg-12">
                  <p class="collapse-in mb-lg-6 mt-lg-2">{{ t('faq.yes_the_website_can_be_accessed') }}</p>
            </div>
          </details>
        </div>
        <div class="v-col v-col--cols-12 my-2 light-blue-bg">
          <details class="faq">
            <summary><h6>{{ t('faq.are_there_plans_to_translate_the') }}<i class="fas fa-angle-down ps-4"></i></h6></summary>
            <div class="ms-lg-12">
                  <p class="collapse-in mb-lg-6 mt-lg-2" v-html="t('faq.yes_the_site_is_currently_translated')"></p>
            </div>
          </details>
        </div>
        <div class="v-col v-col--cols-12 my-2 light-blue-bg">
          <details class="faq">
            <summary><h6>{{ t('faq.will_representable_org_continue_to_be') }}<i class="fas fa-angle-down ps-4"></i></h6></summary>
            <div class="ms-lg-12">
                  <p class="collapse-in mb-lg-6 mt-lg-2">{{ t('faq.yes_representable_org_was_created_to') }}</p>
            </div>
          </details>
        </div>
        <div class="v-col v-col--cols-12 my-2 light-blue-bg">
          <details class="faq">
            <summary><h6><span v-html="t('faq.why_are_data_layers_such_as')"></span><i class="fas fa-angle-down ps-4"></i></h6></summary>
            <div class="ms-lg-12">
                  <p class="collapse-in mb-lg-6 mt-lg-2" v-html="t('faq.before_users_draw_their_maps_we')"></p>
            </div>
          </details>
        </div>
        <div class="v-col v-col--cols-12 my-2 light-blue-bg">
          <details class="faq">
            <summary><h6>{{ t('faq.can_i_edit_my_community_map') }}<i class="fas fa-angle-down ps-4"></i></h6></summary>
            <div class="ms-lg-12">
                  <p class="collapse-in mb-lg-6 mt-lg-2" v-html="t('faq.currently_representable_does_not_have_the')"></p>
            </div>
          </details>
        </div>
        <div class="v-col d-none v-col--cols-12 my-2 light-blue-bg">
          <details class="faq">
            <summary><h6>{{ t('faq.can_i_edit_my_community_map') }}<i class="fas fa-angle-down ps-4"></i></h6></summary>
            <div class="ms-lg-12">
                  <p class="collapse-in mb-lg-6 mt-lg-2">{{ t('faq.you_can_edit_your_community_for') }}</p>
            </div>
          </details>
        </div>
        <div class="v-col d-none v-col--cols-12 my-2 light-blue-bg">
          <details class="faq">
            <summary><h6>{{ t('faq.can_i_draw_a_community_in') }}<i class="fas fa-angle-down ps-4"></i></h6></summary>
            <div class="ms-lg-12">
                  <p class="collapse-in mb-lg-6 mt-lg-2">{{ t('faq.yes_when_you_start_the_mapping') }}</p>
            </div>
          </details>
        </div>
        <div class="v-col d-none v-col--cols-12 my-2 light-blue-bg">
          <details class="faq">
            <summary><h6>{{ t('faq.in_addition_to_drawing_a_map') }}<i class="fas fa-angle-down ps-4"></i></h6></summary>
            <div class="ms-lg-12">
                  <p class="collapse-in mb-lg-6 mt-lg-2" v-html="t('faq.you_can_browse_all_of_the')"></p>
            </div>
          </details>
        </div>
        <h3 class="blue-text ms-4 mt-4">{{ t('faq.for_organizations') }}</h3>
        <div class="v-col v-col--cols-12 my-2 light-blue-bg">
          <details class="faq">
            <summary><h6>{{ t('faq.my_organization_has_decided_that_we') }}<i class="fas fa-angle-down ps-4"></i></h6></summary>
            <div class="ms-lg-12">
                  <p class="collapse-in ms-6" v-html="t('faq.welcome_to_representable_please_look_over')"></p>
            </div>
          </details>
        </div>
        <div class="v-col v-col--cols-12 my-2 light-blue-bg">
          <details class="faq">
            <summary><h6>{{ t('faq.how_is_representable_different_from_other') }}<i class="fas fa-angle-down ps-4"></i></h6></summary>
            <div class="ms-lg-12">
                  <p class="collapse-in ms-6" v-html="t('faq.representable_org_is_a_free_tool')"></p>
            </div>
          </details>
        </div>
        <div class="v-col v-col--cols-12 my-2 light-blue-bg">
          <details class="faq">
            <summary><h6>{{ t('faq.how_can_i_use_the_information') }}<i class="fas fa-angle-down ps-4"></i></h6></summary>
            <div class="ms-lg-12">
                  <p class="collapse-in ms-6" v-html="t('faq.our_organization_toolkit_outlines_several_possibilities')"></p>
            </div>
          </details>
        </div>
        <div class="v-col v-col--cols-12 my-2 light-blue-bg">
          <details class="faq">
            <summary><h6>{{ t('faq.what_mapping_systems_are_compatible_with') }}<i class="fas fa-angle-down ps-4"></i></h6></summary>
            <div class="ms-lg-12">
                  <p class="collapse-in ms-6">{{ t('faq.you_can_upload_a_geojson_file') }}</p>
            </div>
          </details>
        </div>
        <div class="v-col v-col--cols-12 text-body-small px-12 py-6">{{ t('faq.have_more_questions_email_us_at') }}<a href="mailto:team@representable.org">team@representable.org</a>.</div>
      </div>
    </div>
  </div>
</div>
</template>
