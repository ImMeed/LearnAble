import type { ReactNode } from "react";

type SectionHeaderProps = {
  title: string;
  subtitle?: string;
  action?: ReactNode;
  className?: string;
};

function joinClasses(...classes: Array<string | false | null | undefined>) {
  return classes.filter(Boolean).join(" ");
}

export function SectionHeader({ title, subtitle, action, className }: SectionHeaderProps) {
  return (
    <div className={joinClasses("ui-section-header mb-3 flex flex-wrap items-center justify-between gap-3", className)}>
      <div className="ui-section-header-copy">
        <h2 className="m-0 text-[clamp(1.1rem,1.6vw,1.45rem)]">{title}</h2>
        {subtitle ? <p className="muted mt-1">{subtitle}</p> : null}
      </div>
      {action ? <div className="ui-section-header-action inline-flex items-center gap-2">{action}</div> : null}
    </div>
  );
}
