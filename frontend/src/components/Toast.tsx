export interface ToastMessage {
  id: number;
  text: string;
  tone?: "info" | "warning" | "success";
}

interface ToastProps {
  toast: ToastMessage | null;
  onDismiss: () => void;
}

export function Toast({ toast, onDismiss }: ToastProps) {
  if (!toast) return null;

  return (
    <div
      role="status"
      aria-live="polite"
      className="toast-fade-up fixed bottom-5 right-5 z-50 max-w-sm"
    >
      <div className="neo-box-sm flex items-center gap-3 p-3">
        <p className="m-0 text-xs font-semibold leading-snug" style={{ color: "var(--text-dark)" }}>
          {toast.text}
        </p>
        <button
          type="button"
          onClick={onDismiss}
          className="btn btn-outline btn-xs shrink-0"
          aria-label="Dismiss notification"
        >
          Close
        </button>
      </div>
    </div>
  );
}
