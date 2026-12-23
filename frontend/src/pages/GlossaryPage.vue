<script setup>
import { useI18n } from "vue-i18n";

const { t } = useI18n();
</script>

<template>
<div class="v-container v-container--fluid content-blue-bg">
  <div class="v-row v-row--density-compact mx-lg-12 px-lg-12">
    <div class="v-col mx-lg-12 px-lg-12">
      <div class="v-row v-row--density-compact light-blue-bg mx-lg-6 px-lg-12">
        <div class="v-col v-col--cols-12">
          <div class="heading-1 my-6 ms-4">{{ t('glossary.redistricting_glossary') }}</div>
        </div>
      </div>
      <div class="mb-4 white-bg mx-lg-12">
        <div class="v-row v-row--density-compact">
          <div class="v-col v-col--cols-1"></div>
          <div class="v-col v-col--cols-10 mt-4 white-bg">
            <br>
            <h6><b>{{ t('glossary.apportionment') }}</b></h6>
            <p>{{ t('glossary.the_process_of_assigning_electoral_seats') }}</p>
          </div>
          <div class="v-col v-col--cols-1"></div>
        </div>
        <div class="v-row v-row--density-compact">
          <div class="v-col v-col--cols-1"></div>
          <div class="v-col v-col--cols-10 mt-4 white-bg">
            <h6><b>{{ t('glossary.census') }}</b></h6>
            <p>{{ t('glossary.the_census_counts_every_person_living') }}</p>
          </div>
          <div class="v-col v-col--cols-1"></div>
        </div>
        <div class="v-row v-row--density-compact">
          <div class="v-col v-col--cols-1"></div>
          <div class="v-col v-col--cols-10 mt-4 white-bg">
            <h6><b>{{ t('glossary.census_block') }}</b></h6>
            <p>{{ t('glossary.the_smallest_unit_of_geography_of') }}</p>
          </div>
          <div class="v-col v-col--cols-1"></div>
        </div>
        <div class="v-row v-row--density-compact">
          <div class="v-col v-col--cols-1"></div>
          <div class="v-col v-col--cols-10 mt-4 white-bg">
            <h6><b>{{ t('glossary.census_block_group') }}</b></h6>
            <p>{{ t('glossary.a_collection_of_contiguous_census_blocks') }}</p>
          </div>
          <div class="v-col v-col--cols-1"></div>
        </div>
        <div class="v-row v-row--density-compact">
          <div class="v-col v-col--cols-1"></div>
          <div class="v-col v-col--cols-10 mt-4 white-bg">
            <h6><b>{{ t('glossary.redistricting') }}</b></h6>
            <p>{{ t('glossary.when_voting_district_lines_across_the') }}</p>
          </div>
          <div class="v-col v-col--cols-1"></div>
        </div>
        <div class="v-row v-row--density-compact">
          <div class="v-col v-col--cols-1"></div>
          <div class="v-col v-col--cols-10 mt-4 white-bg">
            <h6><b>{{ t('glossary.redistricting_commission') }}</b></h6>
            <p>{{ t('glossary.a_government_body_that_researches_drafts') }}</p>
          </div>
          <div class="v-col v-col--cols-1"></div>
        </div>
        <div class="v-row v-row--density-compact">
          <div class="v-col v-col--cols-1"></div>
          <div class="v-col v-col--cols-10 mt-4 white-bg">
            <h6><b>{{ t('glossary.redistricting_criteria') }}</b></h6>
            <p>{{ t('glossary.the_guidelines_that_state_legislatures_and') }}</p>
          </div>
          <div class="v-col v-col--cols-1"></div>
        </div>
        <div class="v-row v-row--density-compact">
          <div class="v-col v-col--cols-1"></div>
          <div class="v-col v-col--cols-10 mt-4 white-bg">
            <h6><b>{{ t('glossary.communities_of_interest') }}</b></h6>
            <p>{{ t('glossary.a_geographic_area_that_shares_cultural') }}</p>
          </div>
          <div class="v-col v-col--cols-1"></div>
        </div>
        <div class="v-row v-row--density-compact">
          <div class="v-col v-col--cols-1"></div>
          <div class="v-col v-col--cols-10 mt-4 white-bg">
            <h6><b>{{ t('glossary.district') }}</b></h6>
            <p>{{ t('glossary.the_boundaries_that_define_a_group') }}</p>
          </div>
          <div class="v-col v-col--cols-1"></div>
        </div>
        <div class="v-row v-row--density-compact">
          <div class="v-col v-col--cols-1"></div>
          <div class="v-col v-col--cols-10 mt-4 white-bg">
            <h6><b>{{ t('glossary.contiguous_district') }}</b></h6>
            <p>{{ t('glossary.when_there_are_no_gaps_in') }}</p>
          </div>
          <div class="v-col v-col--cols-1"></div>
        </div>
        <div class="v-row v-row--density-compact">
          <div class="v-col v-col--cols-1"></div>
          <div class="v-col v-col--cols-10 mt-4 white-bg">
            <h6><b>{{ t('glossary.geojson') }}</b></h6>
            <p>{{ t('glossary.a_file_that_is_compatible_with') }}</p>
          </div>
          <div class="v-col v-col--cols-1"></div>
        </div>
        <div class="v-row v-row--density-compact">
          <div class="v-col v-col--cols-1"></div>
          <div class="v-col v-col--cols-10 mt-4 white-bg">
            <h6><b>{{ t('glossary.gerrymander') }}</b></h6>
            <p>{{ t('glossary.a_plan_or_map_that_is') }}</p>
          </div>
          <div class="v-col v-col--cols-1"></div>
        </div>
        <div class="v-row v-row--density-compact">
          <div class="v-col v-col--cols-1"></div>
          <div class="v-col v-col--cols-10 mt-4 white-bg">
            <h6><b>{{ t('glossary.cracking') }}</b></h6>
            <p>{{ t('glossary.the_act_of_splitting_apart_members') }}</p>
          </div>
          <div class="v-col v-col--cols-1"></div>
        </div>
        <div class="v-row v-row--density-compact">
          <div class="v-col v-col--cols-1"></div>
          <div class="v-col v-col--cols-10 mt-4 white-bg">
            <h6><b>{{ t('glossary.packing') }}</b></h6>
            <p>{{ t('glossary.the_act_of_grouping_together_members') }}</p>
          </div>
          <br>
          <div class="v-col v-col--cols-1"></div>
        </div>
      </div>
      <div class="v-row v-row--density-compact mx-lg-12 mb-12">
        <div class="v-col v-col--cols-1"></div>
        <div class="v-col v-col--cols-10 light-blue-bg text-body-small">
          <div class="mx-4 blue-text">
            <p class="my-4"><b>{{ t('glossary.more_information') }}</b></p>
            <p class="text-break" style="overflow-wrap: break-word">https://www.ncsl.org/research/redistricting/the-redistricting-lexicon-glossary.aspx <br>“What is the 2020 Census?”, US Department of Commerce, <br>https://2020census.gov/en/what-is-2020-census.html<br>https://www.ncsl.org/research/redistricting/the-redistricting-lexicon-glossary.aspx</p>
          </div>
        </div>
        <div class="v-col v-col--cols-1"></div>
      </div>
    </div>
  </div>
</div>
</template>
