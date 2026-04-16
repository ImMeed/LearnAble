import type { ReactNode } from "react";

type StatusTone = "neutral" | "info" | "success" | "warning" | "danger";

type StatusChipProps = {
  tone?: StatusTone;
  children: ReactNode;
  className?: string;
};

function joinClasses(...classes: Array<string | false | null | undefined>) {
  return classes.filter(Boolean).join(" ");
}

const toneClasses: Record<StatusTone, string> = {
  neutral: "border-surface-outline bg-surface-soft text-foreground",
  info: "border-primary bg-surface-tint text-primary",
  success: "border-secondary bg-surface-soft text-foreground",
  warning: "border-accent bg-surface-soft text-foreground",
  danger: "border-destructive bg-surface-soft text-destructive",
};

export function StatusChip({ tone = "neutral", children, className }: StatusChipProps) {
  return (
    <span
      className={joinClasses(
        "ui-status-chip inline-flex items-center rounded-full border px-2.5 py-1 text-xs font-semibold",
        toneClasses[tone],
        className,
      )}
    >
      {children}
    </span>
  );
}
