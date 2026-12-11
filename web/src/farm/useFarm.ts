import { useCallback, useEffect, useState } from "react";

import { errorMessage } from "../hooks/useAction.ts";
import { type Farm, loadFarm } from "./api.ts";

const REFRESH_MS = 2000;

/** The farm, reloaded every two seconds. Keeps the last known state when a reload fails. */
export function useFarm(): { farm: Farm | null; error: string | null; reload: () => Promise<void> } {
  const [farm, setFarm] = useState<Farm | null>(null);
  const [error, setError] = useState<string | null>(null);

  const reload = useCallback(async () => {
    try {
      setFarm(await loadFarm());
      setError(null);
    } catch (cause) {
      setError(errorMessage(cause));
    }
  }, []);

  useEffect(() => {
    let timer: number | undefined;
    let stopped = false;
    const tick = async () => {
      await reload();
      if (!stopped) timer = window.setTimeout(tick, REFRESH_MS);
    };
    void tick();
    return () => {
      stopped = true;
      window.clearTimeout(timer);
    };
  }, [reload]);

  return { farm, error, reload };
}
