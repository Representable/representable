/* Vuetify, set up once for every page. */
import "./text-defaults.css";
import "vuetify/styles";
import { createVuetify } from "vuetify";
import { aliases, fa } from "vuetify/iconsets/fa";

export const vuetify = createVuetify({
  // Font Awesome is already loaded site-wide
  icons: { defaultSet: "fa", aliases, sets: { fa } },
  theme: {
    defaultTheme: "light",
    themes: {
      light: { colors: { brand: "#2a94f4", background: "#f2f9ff" } },
    },
  },
});
