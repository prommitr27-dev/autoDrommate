import { type FormEvent, type ReactNode } from "react";
import { useTranslation } from "react-i18next";

interface DialogProps {
  title: string;
  children: ReactNode;
  onClose: () => void;
  onSubmit?: (event: FormEvent<HTMLFormElement>) => void;
  submitLabel?: string;
  isSubmitting?: boolean;
  destructive?: boolean;
}

export function Dialog({ title, children, onClose, onSubmit, submitLabel, isSubmitting, destructive }: DialogProps) {
  const { t } = useTranslation();
  const content = <div className="dialog-panel"><div className="dialog-heading"><h2>{title}</h2><button className="icon-button" onClick={onClose} aria-label={t("common.cancel")}>×</button></div>{children}</div>;
  return <div className="dialog-backdrop" role="presentation"><div role="dialog" aria-modal="true" aria-label={title}>{onSubmit ? <form onSubmit={onSubmit}>{content}<div className="dialog-actions"><button type="button" className="button secondary" onClick={onClose}>{t("common.cancel")}</button><button type="submit" className={`button ${destructive ? "danger" : ""}`} disabled={isSubmitting}>{isSubmitting ? t("common.loading") : submitLabel}</button></div></form> : content}</div></div>;
}
