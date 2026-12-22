/*
 * The submission page: a Vue map inside a Django-rendered page. The rest of this
 * file wires up that page's download, sharing, and "thank you" controls.
 * jQuery (Bootstrap modals), jsPDF, mixpanel and publicCommentLinks are globals.
 */
import { createApp } from "vue";
import { i18n } from "../i18n/index.js";
import SubmissionMap from "../components/SubmissionMap.vue";
import { readPageData } from "../map/create_map.js";

const pageData = readPageData("submission-data");
const submissionPath = `/submission/${pageData.entry_id}`;
let communityMap = null;

createApp(SubmissionMap, {
  pageData,
  onMapReady(readyMap) {
    communityMap = readyMap;
    const nearbyCommunitiesLink = document.getElementById("map-page-link");
    nearbyCommunitiesLink.href += `/${readyMap.center.lng}/${readyMap.center.lat}`;
    if (window.location.search.includes("pdf=true")) exportPdfAfter(4000);
  },
})
  .use(i18n)
  .mount("#submission-map-app");

function exportPdfAfter(delayInMilliseconds) {
  communityMap.fitToCommunity();
  // wait for the refitted map tiles to finish drawing
  setTimeout(savePdf, delayInMilliseconds);
}

function savePdf() {
  const pdf = new jsPDF();
  const elementById = (id) => document.getElementById(id);
  pdf.fromHTML(elementById("pdfName"), 20, 20, { width: 180 });
  pdf.fromHTML(elementById("pdfCreatedWith"), 20, 32, { width: 180 });
  pdf.setFontSize(12);
  pdf.text(20, 45, pdf.splitTextToSize(`View this community at: ${window.location.href}`, 180));
  if (elementById("pdfDrive")) {
    pdf.text(20, 63, `Organization: ${elementById("pdfOrg").textContent}`);
    pdf.text(20, 69, `Community Mapping Drive: ${elementById("pdfDrive").textContent}`);
  }

  const mapCanvas = communityMap.map.getCanvas();
  const { width, height } = mapCanvas.getBoundingClientRect();
  pdf.addImage(mapCanvas.toDataURL("image/png"), "PNG", 20, 75, 170, (height * 170) / width);

  pdf.addPage();
  pdf.setFontSize(24);
  pdf.text(20, 20, "Community Information");
  // jsPDF cannot render characters outside ASCII
  pdf.fromHTML(elementById("pdfInfo").outerHTML.replace(/[^\x00-\x7F]/g, ""), 20, 25, { width: 180 });

  const fileName = elementById("pdfName").textContent.trim().replace(/ /g, "_").replace(/[^\x00-\x7F]|[\r\n]/g, "");
  pdf.save(`${fileName}.pdf`);
}

function onClick(selector, handleClick) {
  document.querySelectorAll(selector).forEach((element) => element.addEventListener("click", handleClick));
}

onClick("[data-toggle-answer]", (event) => {
  const button = event.currentTarget;
  $(button.parentNode.querySelector(".collapse")).collapse("toggle");
  button.querySelector("i").classList.toggle("fa-angle-up");
  button.querySelector("i").classList.toggle("fa-angle-down");
});

onClick("[data-copy-page-link]", async (event) => {
  event.preventDefault();
  await navigator.clipboard.writeText(window.location.href);
  event.currentTarget.textContent = "Copied!";
});

onClick("#pdf-button", () => {
  if (pageData.state_abbreviation in publicCommentLinks) $("#pdf-comment-modal").modal("show");
  exportPdfAfter(1500);
});
onClick("#pdf-button-modal", () => {
  window.location.href = `${submissionPath}?pdf=true`;
});
onClick(".geojson-button", () => $("#thanksModal").modal("hide"));
$("#geojson-explain-modal").on("show.bs.modal", () => document.getElementById("hidden-download-geojson").click());

for (const [trackedElementId, fileType] of [["geojson-download-mix", "GeoJSON"], ["pdf-download-mix", "PDF"], ["csv-download-mix", "CSV"]]) {
  onClick(`#${trackedElementId}`, () => mixpanel.track(`Downloaded community as ${fileType}`));
}

const publicCommentUrl = publicCommentLinks[pageData.state_abbreviation];
if (publicCommentUrl) {
  for (const linkId of ["public-comment-link-modal", "public-comment-link"]) {
    Object.assign(document.getElementById(linkId), { href: publicCommentUrl, target: "_blank" });
  }
} else {
  document.getElementById("public-comment-card").hidden = true;
}

if (pageData.is_thanks) {
  $("#thanksModal").modal("show");
  $("#thanksModal").on("hidden.bs.modal", () => {
    window.location.href = submissionPath;
  });
  // keep the back button from returning to the already-submitted form
  history.pushState(null, "", document.URL);
  window.addEventListener("popstate", () => history.pushState(null, "", document.URL));
}
