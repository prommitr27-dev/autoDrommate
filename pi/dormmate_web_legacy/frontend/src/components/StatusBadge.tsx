import { useTranslation } from "react-i18next";
export function StatusBadge({ active, labels }: { active: boolean; labels?: [string, string] }) {
  const { t } = useTranslation(); const resolved = labels ?? [t("status.active"), t("status.inactive")];
  return <span className={`badge ${active ? "active" : "inactive"}`}>{active ? resolved[0] : resolved[1]}</span>;
}
