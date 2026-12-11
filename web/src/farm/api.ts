import { type Board, namePath, type PortStatus, tagPath } from "./farm.ts";

export interface Farm {
  ports: PortStatus[];
  boards: Board[];
}

async function call<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(path, init);
  } catch {
    throw new Error("the boardfarm server does not answer");
  }
  const body: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const known = typeof body === "object" && body !== null && "error" in body;
    throw new Error(known ? String(body.error) : `the server answered ${response.status}`);
  }
  return body as T;
}

export async function loadFarm(): Promise<Farm> {
  const [ports, boards] = await Promise.all([call<PortStatus[]>("/ports"), call<Board[]>("/boards")]);
  return { ports, boards };
}

export const addTag = (board: Board, tag: string): Promise<Board> => call(tagPath(board, tag), { method: "PUT" });

export const removeTag = (board: Board, tag: string): Promise<object> =>
  call(tagPath(board, tag), { method: "DELETE" });

/** Name a board, or forget its name when given an empty one. */
export const renameBoard = (board: Board, name: string): Promise<object> =>
  name ? call(namePath(board, name), { method: "PUT" }) : call(namePath(board), { method: "DELETE" });

/** Replace a tag. The new one is added first, so that a refused tag does not lose the old one. */
export async function changeTag(board: Board, from: string, to: string): Promise<void> {
  if (from === to) return;
  await addTag(board, to);
  await removeTag(board, from);
}
