/*
 * The one Vue app. Django routes the request and names the page component to
 * draw; each component is loaded only on the page that uses it. A page that has
 * an "api_url" gets what that endpoint returns as its pageData.
 */
import { createApp, h } from "vue";
import { i18n } from "../i18n/index.js";
import { vuetify } from "../plugins/vuetify.js";
import { readPageData } from "../map/create_map.js";
import { requestJson } from "../api_client.js";
import AppToast from "../components/shared/AppToast.vue";
import { showToast, showToastFromPreviousPage } from "../composables/toast.js";

const pageComponents = import.meta.glob("./*Page.vue");

async function mountPage() {
  const { component, data } = readPageData("vue-page");
  const loadPageComponent = pageComponents[`./${component}.vue`];
  if (!loadPageComponent) throw new Error(`There is no page component called ${component}`);

  const [pageModule, pageData] = await Promise.all([
    loadPageComponent(),
    data.api_url ? requestJson(data.api_url) : data,
  ]);
  const app = createApp({ render: () => [h(pageModule.default, { pageData }), h(AppToast)] });
  // a failed delete, copy or download would otherwise do nothing visible
  app.config.errorHandler = (error) => {
    showToast(i18n.global.t("request_failed"), "error");
    console.error(error);
  };
  app.use(i18n).use(vuetify).mount("#vue-page-app");
  showToastFromPreviousPage();
}

mountPage().catch((error) => {
  createApp({ render: () => h("p", { role: "alert", class: "text-center pa-12" }, i18n.global.t("page_load_failed")) })
    .mount("#vue-page-app");
  throw error;
});
