/* The navbar and footer that every page shares. */
import { createApp } from "vue";
import { vuetify } from "../plugins/vuetify.js";
import SiteHeader from "../components/layout/SiteHeader.vue";
import SiteFooter from "../components/layout/SiteFooter.vue";

const site = JSON.parse(document.getElementById("site-data").textContent);

for (const [selector, component] of [["#site-header", SiteHeader], ["#site-footer", SiteFooter]]) {
  if (document.querySelector(selector)) createApp(component, { site }).use(vuetify).mount(selector);
}
