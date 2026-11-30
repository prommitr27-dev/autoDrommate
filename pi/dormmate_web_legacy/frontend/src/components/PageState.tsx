import { useTranslation } from "react-i18next";

export function LoadingState() {
  const { t } = useTranslation();
  return <div className="page-state">{t("common.loading")}</div>;
}
export function EmptyState({ children }: { children: string }) { return <div className="page-state empty">{children}</div>; }
