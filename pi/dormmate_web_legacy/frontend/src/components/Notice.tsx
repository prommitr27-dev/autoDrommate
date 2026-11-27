export function Notice({ tone = "error", children }: { tone?: "error" | "success" | "info"; children: string }) {
  return <div className={`notice ${tone}`} role={tone === "error" ? "alert" : "status"}>{children}</div>;
}
