import assert from "node:assert/strict";
import { test } from "node:test";

import { type Board, groupByHub, type PortStatus, tagPath } from "./farm.ts";

const port = (hub: string, number: number): PortStatus => ({ port: { hub, number }, power: "on", device: null });

test("ports are grouped by hub, in port order", () => {
  // The API lists cascaded ports where their hub sits, so port 4 of the first hub comes last.
  const statuses = [port("3-6", 1), port("3-6.3.4", 1), port("3-6.3", 2), port("3-6.3", 1), port("3-6", 4)];
  const groups = groupByHub(statuses).map(([hub, ports]) => [hub, ports.map((status) => status.port.number)]);
  assert.deepEqual(groups, [
    ["3-6", [1, 4]],
    ["3-6.3", [1, 2]],
    ["3-6.3.4", [1]],
  ]);
});

test("serial numbers and tags are escaped in URLs", () => {
  const board: Board = { serial: "A/1 ?", port: { hub: "3-6.3", number: 2 }, model: null, product: null, tags: [] };
  assert.equal(tagPath(board, "a/b"), "/boards/A%2F1%20%3F/3-6.3/2/tags/a%2Fb");
});
