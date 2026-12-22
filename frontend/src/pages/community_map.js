import { createApp } from "vue";
import { i18n } from "../i18n/index.js";
import CommunityMapPage from "../components/CommunityMapPage.vue";
import { readPageData } from "../map/create_map.js";

createApp(CommunityMapPage, { pageData: readPageData("community-map-data") }).use(i18n).mount("#community-map-app");
