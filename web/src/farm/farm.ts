/** Mirrors the JSON of the Python API (src/zephyr_boardfarm/adapters/http/boards.py). */

export interface Port {
  hub: string;
  number: number;
}

export interface Device {
  vendor_id: string;
  product_id: string;
  product: string;
  serial: string;
}

export interface PortStatus {
  port: Port;
  power: "on" | "off";
  device: Device | null;
}

export interface Board {
  serial: string;
  port: Port;
  /** Name given by the user. Belongs to the serial number, whatever the port. */
  name: string | null;
  /** Zephyr board name, or the raw disk label of a board not known yet. Null when it cannot be told. */
  model: string | null;
  /** Null when the board is not detected on that port. */
  product: string | null;
  tags: string[];
}

export const portKey = (port: Port): string => `${port.hub}/${port.number}`;

export const boardKey = (board: Board): string => `${board.serial}@${portKey(board.port)}`;

/** The best name there is for a board. */
export const boardTitle = (board: Board): string => board.name ?? board.model ?? board.product ?? "Not detected";

/** Ports by physical hub, each in port order. Cascaded hubs come after their parent. */
export function groupByHub(statuses: PortStatus[]): [string, PortStatus[]][] {
  const groups = new Map<string, PortStatus[]>();
  for (const status of statuses) {
    const group = groups.get(status.port.hub);
    if (group) group.push(status);
    else groups.set(status.port.hub, [status]);
  }
  for (const group of groups.values()) group.sort((a, b) => a.port.number - b.port.number);
  return [...groups].sort(([a], [b]) => a.localeCompare(b, undefined, { numeric: true }));
}

export function boardPath(board: Board): string {
  return ["", "boards", board.serial, board.port.hub, board.port.number].map(encodeURIComponent).join("/");
}

export function namePath(board: Board, name?: string): string {
  return ["", "boards", board.serial, "name", ...(name === undefined ? [] : [name])].map(encodeURIComponent).join("/");
}

export function tagPath(board: Board, tag: string): string {
  return `${boardPath(board)}/tags/${encodeURIComponent(tag)}`;
}
