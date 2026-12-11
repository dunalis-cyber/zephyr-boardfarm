import { useState } from "react";

export const errorMessage = (cause: unknown): string => (cause instanceof Error ? cause.message : String(cause));

/** Runs a change the user asked for, and tells whether it is running or why it failed. */
export function useAction() {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  /** Resolves to whether the action succeeded. Never rejects. */
  const run = async (action: () => Promise<unknown>): Promise<boolean> => {
    setBusy(true);
    try {
      await action();
      setError(null);
      return true;
    } catch (cause) {
      setError(errorMessage(cause));
      return false;
    } finally {
      setBusy(false);
    }
  };

  return { busy, error, run, clearError: () => setError(null) };
}
