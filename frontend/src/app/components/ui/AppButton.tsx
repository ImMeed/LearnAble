import type { ButtonHTMLAttributes, ReactNode } from "react";

type ButtonVariant = "primary" | "secondary" | "ghost" | "success" | "danger";
type ButtonSize = "sm" | "md" | "lg";

type AppButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: ButtonVariant;
  size?: ButtonSize;
  fullWidth?: boolean;
  icon?: ReactNode;
};

function joinClasses(...classes: Array<string | false | null | undefined>) {
  return classes.filter(Boolean).join(" ");
}

const sizeClasses: Record<ButtonSize, string> = {
  sm: "min-h-9 rounded-lg ps-3 pe-3 py-1.5 text-sm",
  md: "min-h-11 rounded-xl ps-4 pe-4 py-2 text-sm",
  lg: "min-h-12 rounded-xl ps-5 pe-5 py-2.5 text-base",
};

const variantClasses: Record<ButtonVariant, string> = {
  primary: "border border-primary bg-primary text-primary-foreground shadow-soft hover:-translate-y-0.5 hover:shadow-medium active:translate-y-0",
  secondary: "border border-surface-outline bg-surface-soft text-foreground shadow-none hover:bg-surface hover:-translate-y-0.5",
  ghost: "border border-transparent bg-transparent text-foreground shadow-none hover:bg-surface-soft",
  success: "border border-secondary bg-secondary text-secondary-foreground shadow-soft hover:-translate-y-0.5 hover:shadow-medium active:translate-y-0",
  danger: "border border-destructive bg-destructive text-destructive-foreground shadow-soft hover:-translate-y-0.5 hover:shadow-medium active:translate-y-0",
};

export function AppButton({
  variant = "primary",
  size = "md",
  fullWidth = false,
  icon,
  className,
  children,
  type = "button",
  ...props
}: AppButtonProps) {
  return (
    <button
      type={type}
      className={joinClasses(
        "ui-btn inline-flex items-center justify-center gap-2 font-semibold leading-none transition duration-200 ease-expressive",
        "disabled:cursor-not-allowed disabled:opacity-60 disabled:shadow-none",
        "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-background",
        sizeClasses[size],
        variantClasses[variant],
        fullWidth && "w-full",
        className,
      )}
      {...props}
    >
      {icon ? <span className="ui-btn-icon inline-flex items-center justify-center" aria-hidden="true">{icon}</span> : null}
      <span>{children}</span>
    </button>
  );
}
