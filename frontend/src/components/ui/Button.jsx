import React from "react";

const VARIANTS = {
  primary:
    "bg-[var(--accent)] text-white hover:opacity-90 border border-transparent",
  secondary:
    "bg-[var(--bg-elevated)] text-[var(--text-primary)] hover:bg-[var(--bg-hover)] border border-[var(--border-default)]",
  ghost:
    "bg-transparent text-[var(--text-secondary)] hover:bg-[var(--bg-hover)] hover:text-[var(--text-primary)] border border-transparent",
  danger:
    "bg-[var(--danger)] text-white hover:opacity-90 border border-transparent",
};

const SIZES = {
  sm: "h-7 px-2.5 text-xs rounded-[var(--radius-sm)] gap-1.5",
  md: "h-8 px-3 text-xs font-medium rounded-[var(--radius-md)] gap-2",
  lg: "h-9 px-4 text-sm font-medium rounded-[var(--radius-md)] gap-2",
};

export function Button({
  variant = "primary",
  size = "md",
  className = "",
  disabled = false,
  type = "button",
  children,
  ...props
}) {
  return (
    <button
      type={type}
      disabled={disabled}
      className={`inline-flex items-center justify-center transition-colors duration-100 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--border-focus)] disabled:opacity-50 disabled:pointer-events-none ${VARIANTS[variant] || VARIANTS.primary} ${SIZES[size] || SIZES.md} ${className}`}
      {...props}
    >
      {children}
    </button>
  );
}

export function IconButton({
  label,
  variant = "ghost",
  size = "md",
  className = "",
  children,
  ...props
}) {
  const box = size === "sm" ? "h-7 w-7" : size === "lg" ? "h-9 w-9" : "h-8 w-8";
  return (
    <Button
      variant={variant}
      aria-label={label}
      title={label}
      className={`${box} p-0 ${className}`}
      {...props}
    >
      {children}
    </Button>
  );
}
