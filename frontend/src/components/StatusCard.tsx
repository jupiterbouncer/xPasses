interface StatusCardProps {
  variant: "loading" | "empty" | "error";
  title: string;
  description: string;
  actionLabel?: string;
  onAction?: () => void;
}

export function StatusCard({
  variant,
  title,
  description,
  actionLabel,
  onAction,
}: StatusCardProps) {
  const pillClass =
    variant === "loading"
      ? "badge-info"
      : variant === "error"
        ? "badge-danger"
        : "badge-neutral";

  const label =
    variant === "loading" ? "Loading" : variant === "error" ? "Error" : "No data";

  return (
    <div className="neo-card flex flex-col items-center justify-center py-10 text-center">
      <span className={`badge ${pillClass} mb-2.5`}>{label}</span>
      <h3 className="font-heading m-0 text-base font-bold" style={{ color: "var(--text-dark)" }}>
        {title}
      </h3>
      <p className="mt-1.5 max-w-md text-xs leading-relaxed" style={{ color: "var(--text-muted)" }}>
        {description}
      </p>
      {actionLabel && onAction && (
        <button type="button" onClick={onAction} className="btn btn-primary btn-sm mt-4">
          {actionLabel}
        </button>
      )}
    </div>
  );
}
