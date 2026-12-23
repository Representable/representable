<script setup>
/* One community: its map, downloads, survey answers, and submitting it to a drive. */
import { computed, onMounted, ref } from "vue";
import { useI18n } from "vue-i18n";
import { requestJson } from "../api_client.js";
import AppShell from "../components/layout/AppShell.vue";
import { VBtn } from "vuetify/components/VBtn";
import { VCard, VCardActions, VCardText, VCardTitle } from "vuetify/components/VCard";
import { VChip } from "vuetify/components/VChip";
import { VDialog } from "vuetify/components/VDialog";
import { VExpansionPanel, VExpansionPanelText, VExpansionPanelTitle, VExpansionPanels } from "vuetify/components/VExpansionPanel";
import { VCol, VContainer, VRow } from "vuetify/components/VGrid";
import { VSelect } from "vuetify/components/VSelect";
import SubmissionMap from "../components/map/SubmissionMap.vue";

import { showToast, showToastOnNextPage } from "../composables/toast.js";

const props = defineProps({ pageData: { type: Object, required: true } });
const { t } = useI18n();
const data = props.pageData;
const submissionPath = `/submission/${data.entry_id}`;

const QUESTIONS = [
  { key: "comm_activities", lines: ["q_activities_1", "q_activities_2"], examples: "q_activities_examples" },
  { key: "cultural_interests", lines: ["q_cultural_1", "q_cultural_2"], examples: "q_cultural_examples" },
  { key: "economic_interests", lines: ["q_economic_1", "q_economic_2"], examples: "q_economic_examples" },
  { key: "other_considerations", lines: ["q_needs_1", "q_needs_2", "q_needs_3"], examples: "q_needs_examples" },
];
const answered = [
  ...QUESTIONS.filter(({ key }) => data.answers[key]).map(({ key }) => ({ title: t(`submission.${key}`), response: data.answers[key] })),
  ...(data.custom_question && data.custom_response ? [{ title: data.custom_question, response: data.custom_response }] : []),
];

const publicCommentUrl = publicCommentLinks[data.state_abbreviation];
const exportUrl = (fileType) =>
  `/export/${fileType}/${data.export_path_state ? `${data.export_path_state}/` : ""}?map_id=${data.entry_id}`;

const dialog = ref({ geojson: false, publicComment: false, details: false, thanks: false });
const selectedDrive = ref(data.drive_choices[0]?.value);
const hiddenGeojsonLink = ref(null);
const mapCenter = ref(null);
const mapPageUrl = computed(() =>
  mapCenter.value ? `${data.map_page_url}/${mapCenter.value.lng}/${mapCenter.value.lat}` : data.map_page_url
);
let communityMap = null;

async function addToDrive() {
  await requestJson(`/api/submissions/${data.entry_id}/drive/`, { method: "POST", body: { drive_id: selectedDrive.value } });
  showToastOnNextPage(t("toast.added_to_drive"));
  window.location.reload();
}

const track = (fileType) => mixpanel.track(`Downloaded community as ${fileType}`);

function onMapReady(readyMap) {
  communityMap = readyMap;
  mapCenter.value = readyMap.center;
  if (window.location.search.includes("pdf=true")) exportPdfAfter(4000);
}

function exportPdfAfter(delayInMilliseconds) {
  if (!communityMap) return;
  communityMap.fitToCommunity();
  // wait for the refitted map tiles to finish drawing
  setTimeout(savePdf, delayInMilliseconds);
}

async function savePdf() {
  const { jsPDF } = await import("jspdf");
  const pdf = new jsPDF();
  let top = 20;
  /** Writes wrapped text, moving to a new page when this one is full. */
  function write(text, size = 12, gap = 3) {
    pdf.setFontSize(size);
    for (const line of pdf.splitTextToSize(String(text), 170)) {
      if (top > 280) {
        pdf.addPage();
        top = 20;
      }
      pdf.text(line, 20, top);
      top += size / 2;
    }
    top += gap;
  }

  write(data.entry_name, 22);
  write("This map was created at Representable.org", 10);
  write(`View this community at: ${window.location.origin}${submissionPath}`);
  if (data.drive_name) {
    write(`Organization: ${data.organization_name}`, 12, 0);
    write(`Community Mapping Drive: ${data.drive_name}`);
  }
  const mapCanvas = communityMap.map.getCanvas();
  const { width, height } = mapCanvas.getBoundingClientRect();
  pdf.addImage(mapCanvas.toDataURL("image/png"), "PNG", 20, top, 170, (height * 170) / width);

  pdf.addPage();
  top = 20;
  write(t("submission.info_title"), 24);
  for (const { title, response } of answered) {
    write(title, 16);
    write(response);
  }
  pdf.save(`${data.file_name.replace(/[^\x20-\x7E]/g, "")}.pdf`);
}

function downloadPdf() {
  track("PDF");
  if (publicCommentUrl) dialog.value.publicComment = true;
  exportPdfAfter(1500);
}

function explainGeojson() {
  track("GeoJSON");
  hiddenGeojsonLink.value.click();
  dialog.value.geojson = true;
}

async function copyLink() {
  await navigator.clipboard.writeText(window.location.href);
  showToast(t("toast.link_copied"));
}

/** Reloading on the plain address drops the "thank you" state. */
function leaveThanks() {
  window.location.href = submissionPath;
}

onMounted(() => {
  if (!data.is_thanks) return;
  dialog.value.thanks = true;
  // keep the back button from returning to the already-submitted form
  history.pushState(null, "", document.URL);
  window.addEventListener("popstate", () => history.pushState(null, "", document.URL));
});
</script>

<template>
  <AppShell>
    <VContainer max-width="1200">
      <VRow>
        <VCol cols="12" lg="7" order="1" order-lg="2">
          <VCard flat rounded="lg" class="mb-3 d-lg-none text-center" :title="data.entry_name" :subtitle="data.drive_name" />
          <SubmissionMap :page-data="data" @map-ready="onMapReady" />
          <VCard flat rounded="lg" class="mt-3" :href="mapPageUrl" target="_blank">
            <VCardText class="text-brand">{{ t("submission.other_maps") }} <i class="far fa-arrow-alt-circle-right"></i></VCardText>
          </VCard>
        </VCol>

        <VCol cols="12" lg="5" order="2" order-lg="1">
          <VCard flat rounded="lg" class="mb-3 d-none d-lg-block" :title="data.entry_name" :subtitle="data.drive_name" />

          <VCard flat rounded="lg" class="mb-3" :title="t('submission.download_title')">
            <VCardText>
              <p>{{ t("submission.download_note") }}</p>
              <VRow density="compact">
                <VCol cols="12" sm="4">
                  <VBtn block rounded="pill" color="brand" @click="explainGeojson">GeoJSON</VBtn>
                </VCol>
                <VCol cols="12" sm="4">
                  <VBtn block rounded="pill" color="brand" @click="downloadPdf">PDF</VBtn>
                </VCol>
                <VCol cols="12" sm="4">
                  <VBtn block rounded="pill" color="brand" :href="exportUrl('csv')" :download="`${data.file_name}.zip`" @click="track('CSV')">CSV</VBtn>
                </VCol>
              </VRow>
              <a ref="hiddenGeojsonLink" :href="exportUrl('geojson')" :download="`${data.file_name}.zip`" hidden></a>
              <p class="mt-3">
                {{ t("submission.copy_before") }}
                <a href="#" @click.prevent="copyLink">{{ t("submission.copy_link_text") }}</a>
                {{ t("submission.copy_after") }}
              </p>
            </VCardText>
          </VCard>

          <VCard v-if="data.drive_choices.length" flat rounded="lg" class="mb-3" :title="t('submission.submit_title')">
            <VCardText>
              <p class="mb-3">{{ t("submission.submit_note") }}</p>
              <form @submit.prevent="addToDrive">
                <VSelect v-model="selectedDrive" :items="data.drive_choices" :aria-label="t('submission.submit_title')" variant="outlined" density="comfortable" hide-details />
                <div class="text-center mt-3">
                  <VBtn type="submit" rounded="pill" color="brand">{{ t("submission.submit") }}</VBtn>
                </div>
              </form>
            </VCardText>
          </VCard>

          <VCard flat rounded="lg" class="mb-3">
            <VCardTitle>
              {{ t("submission.info_title") }}
              <VBtn icon="far fa-question-circle" variant="text" size="small" :aria-label="t('submission.details_title')" @click="dialog.details = true" />
            </VCardTitle>
            <VCardText>
              <VChip v-for="tag in data.tags" :key="tag" color="brand" size="small" class="mr-1 mb-3">{{ tag }}</VChip>
              <VExpansionPanels multiple>
                <VExpansionPanel v-for="answer in answered" :key="answer.title" elevation="0" bg-color="blue-lighten-5">
                  <VExpansionPanelTitle class="text-brand font-weight-bold">{{ answer.title }}</VExpansionPanelTitle>
                  <VExpansionPanelText class="user-text">{{ answer.response }}</VExpansionPanelText>
                </VExpansionPanel>
              </VExpansionPanels>
            </VCardText>
          </VCard>

          <VCard v-if="publicCommentUrl" flat rounded="lg" class="mb-3" :title="t('submission.state_title')">
            <VCardText>
              <p class="mb-2">{{ t("submission.state_note") }}</p>
              <a :href="publicCommentUrl" target="_blank">{{ t("submission.portal") }} <i class="far fa-arrow-alt-circle-right"></i></a>
            </VCardText>
          </VCard>
        </VCol>
      </VRow>
    </VContainer>

    <VDialog v-model="dialog.thanks" max-width="600" @after-leave="leaveThanks">
      <VCard rounded="xl" title="Congratulations!">
        <VCardText class="text-center">
          <p>{{ t("submission.thanks_ready") }}</p>
          <p class="mb-4"><b>{{ t("submission.thanks_impact") }}</b></p>
          <VBtn variant="outlined" rounded="pill" class="ma-1" :href="`${submissionPath}?pdf=true`">{{ t("submission.export_pdf") }}</VBtn>
          <VBtn variant="outlined" rounded="pill" class="ma-1" @click="explainGeojson">{{ t("submission.export_geojson") }}</VBtn>
          <VBtn variant="outlined" rounded="pill" class="ma-1" @click="copyLink">{{ t("submission.copy_link_button") }}</VBtn>
          <p class="mt-4">To submit your community as public testimony, you can download it as a pdf or share a link. To draw voting districts, you can upload the geoJSON file to mapping softwares such as District Builder, or Dave’s Redistricting App.</p>
        </VCardText>
        <VCardActions>
          <VBtn class="ml-auto" @click="dialog.thanks = false">OK</VBtn>
        </VCardActions>
      </VCard>
    </VDialog>

    <VDialog v-model="dialog.geojson" max-width="500">
      <VCard :title="t('submission.geojson_title')">
        <VCardText>{{ t("submission.geojson_note") }}</VCardText>
        <VCardActions><VBtn class="ml-auto" @click="dialog.geojson = false">OK</VBtn></VCardActions>
      </VCard>
    </VDialog>

    <VDialog v-model="dialog.publicComment" max-width="700">
      <VCard :title="t('submission.send_title')">
        <VCardText>
          <p class="mb-3">{{ t("submission.send_note") }}</p>
          <a :href="publicCommentUrl" target="_blank">{{ t("submission.portal") }} <i class="far fa-arrow-alt-circle-right"></i></a>
        </VCardText>
        <VCardActions><VBtn class="ml-auto" @click="dialog.publicComment = false">OK</VBtn></VCardActions>
      </VCard>
    </VDialog>

    <VDialog v-model="dialog.details" max-width="800" scrollable>
      <VCard :title="t('submission.details_title')">
        <VCardText>
          <p class="mb-3">{{ t("submission.details_note") }}</p>
          <VExpansionPanels>
            <VExpansionPanel v-for="question in QUESTIONS" :key="question.key" :title="t(`submission.${question.key}`)">
              <VExpansionPanelText>
                <p><b>{{ t("submission.think_more") }}</b></p>
                <ul class="pl-6 my-2">
                  <li v-for="line in question.lines" :key="line">{{ t(`submission.${line}`) }}</li>
                </ul>
                <p class="text-brand"><b>{{ t(`submission.${question.examples}_title`) }}</b> {{ t(`submission.${question.examples}`) }}</p>
                <p v-if="data.answers[question.key]" class="mt-3 user-text"><b>{{ t("submission.your_response") }}</b> {{ data.answers[question.key] }}</p>
              </VExpansionPanelText>
            </VExpansionPanel>
          </VExpansionPanels>
          <template v-if="data.custom_question">
            <p class="mt-4"><b>{{ data.custom_question }}</b></p>
            <p v-if="data.custom_response" class="user-text"><b>{{ t("submission.your_response") }}</b> {{ data.custom_response }}</p>
          </template>
        </VCardText>
        <VCardActions><VBtn class="ml-auto" @click="dialog.details = false">OK</VBtn></VCardActions>
      </VCard>
    </VDialog>
  </AppShell>
</template>
