/*
 * Translations for the Vue pages. Django picks the language for each request and
 * puts it on <html lang>; a message missing from a locale falls back to English.
 */
import { createI18n } from "vue-i18n";
import ar from "./locales/ar.json";
import en from "./locales/en.json";
import es from "./locales/es.json";
import hmn from "./locales/hmn.json";

const messages = { ar, en, es, hmn };
// Django's codes can carry a region ("en-us")
const language = document.documentElement.lang.split("-")[0];

export const i18n = createI18n({
  legacy: false,
  locale: language in messages ? language : "en",
  fallbackLocale: "en",
  messages,
  // some messages in our own locale files carry inline markup, drawn with v-html
  warnHtmlMessage: false,
  // untranslated messages are expected while locales are incomplete
  missingWarn: false,
  fallbackWarn: false,
});
