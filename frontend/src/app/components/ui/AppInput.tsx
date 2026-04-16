import type { InputHTMLAttributes } from "react";

type AppInputProps = InputHTMLAttributes<HTMLInputElement> & {
  invalid?: boolean;
};

function joinClasses(...classes: Array<string | false | null | undefined>) {
  return classes.filter(Boolean).join(" ");
}

export function AppInput({ invalid = false, className, ...props }: AppInputProps) {
  return (
    <input
      className={joinClasses(
        "ui-input w-full min-h-11 rounded-lg border border-surface-outline bg-surface text-foreground ps-3 pe-3 py-2",
        "transition duration-200 ease-expressive placeholder:text-muted-foreground",
        "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-background",
        invalid && "border-destructive",
        className,
      )}
      {...props}
    />
  );
}
