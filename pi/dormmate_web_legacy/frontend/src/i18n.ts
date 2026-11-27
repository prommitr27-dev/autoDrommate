import i18n from "i18next";
import { initReactI18next } from "react-i18next";

import en from "./locales/en.json";
import th from "./locales/th.json";

export const LANGUAGE_STORAGE_KEY = "dormitory.language";
const saved = localStorage.getItem(LANGUAGE_STORAGE_KEY);
const initialLanguage = saved === "th" || saved === "en" ? saved : "en";

void i18n.use(initReactI18next).init({
  resources: { en: { translation: en }, th: { translation: th } },
  lng: initialLanguage,
  fallbackLng: "en",
  interpolation: { escapeValue: false },
});

i18n.on("languageChanged", (language) => localStorage.setItem(LANGUAGE_STORAGE_KEY, language));

export function localeFor(language: string) { return language === "th" ? "th-TH-u-ca-buddhist" : "en-US"; }
export function formatMoney(value: string | number | null | undefined, language: string) { return value == null ? "—" : `฿${new Intl.NumberFormat(localeFor(language), { minimumFractionDigits: 2, maximumFractionDigits: 2 }).format(Number(value))}`; }
export function formatDate(value: string | Date, language: string, options: Intl.DateTimeFormatOptions = {}) {
  const resolvedOptions: Intl.DateTimeFormatOptions = options.dateStyle || options.timeStyle
    ? options
    : { year: "numeric", month: "long", day: "numeric", ...options };
  return new Intl.DateTimeFormat(localeFor(language), resolvedOptions).format(new Date(value));
}

export default i18n;
