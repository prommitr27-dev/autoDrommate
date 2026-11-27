import { useTranslation } from "react-i18next";

export function LanguageSwitcher() {
  const { i18n, t } = useTranslation();
  return <div className="language-switcher" aria-label={t("language.label")}><button className={i18n.language === "en" ? "active" : ""} onClick={() => void i18n.changeLanguage("en")}>{t("language.english")}</button><button className={i18n.language === "th" ? "active" : ""} onClick={() => void i18n.changeLanguage("th")}>{t("language.thai")}</button></div>;
}
