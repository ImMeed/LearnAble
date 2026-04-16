import type { ElementType, HTMLAttributes, ReactNode } from "react";

type SurfaceTone = "default" | "soft" | "tint";

type SurfaceCardProps<T extends ElementType> = {
  as?: T;
  tone?: SurfaceTone;
  children: ReactNode;
  className?: string;
} & Omit<HTMLAttributes<HTMLElement>, "className" | "children">;

function joinClasses(...classes: Array<string | false | null | undefined>) {
  return classes.filter(Boolean).join(" ");
}

const toneClasses: Record<SurfaceTone, string> = {
  default: "bg-surface",
  soft: "bg-surface-soft",
  tint: "bg-surface-tint",
};

export function SurfaceCard<T extends ElementType = "article">({
  as,
  tone = "default",
  className,
  children,
  ...props
}: SurfaceCardProps<T>) {
  const Component = (as ?? "article") as ElementType;

  return (
    <Component
      className={joinClasses(
        "card ui-card rounded-app border border-surface-outline shadow-soft",
        toneClasses[tone],
        className,
      )}
      {...props}
    >
      {children}
    </Component>
  );
}
