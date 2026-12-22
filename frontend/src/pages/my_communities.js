import { createApp } from "vue";
import { i18n } from "../i18n/index.js";
import MyCommunitiesPage from "../components/MyCommunitiesPage.vue";
import { readPageData } from "../map/create_map.js";

createApp(MyCommunitiesPage, { pageData: readPageData("my-communities-data") }).use(i18n).mount("#my-communities-app");
