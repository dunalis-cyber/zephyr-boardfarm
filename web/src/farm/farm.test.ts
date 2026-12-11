import assert from "node:assert/strict";
import { test } from "node:test";

import { type Board, boardTitle, groupByHub, namePath, type PortStatus, tagPath } from "./farm.ts";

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

test("serial numbers, names and tags are escaped in URLs", () => {
  const board: Board = { serial: "A/1 ?", port: { hub: "3-6.3", number: 2 }, name: null, model: null, product: null, tags: [] };
  assert.equal(tagPath(board, "a/b"), "/boards/A%2F1%20%3F/3-6.3/2/tags/a%2Fb");
  assert.equal(namePath(board, "Bench 1/b"), "/boards/A%2F1%20%3F/name/Bench%201%2Fb");
  assert.equal(namePath(board), "/boards/A%2F1%20%3F/name");
});

test("a board is called by its name, then its model, then its probe", () => {
  const board: Board = { serial: "1", port: { hub: "3-6", number: 1 }, name: "Bench", model: "dk", product: "STLINK", tags: [] };
  assert.equal(boardTitle(board), "Bench");
  assert.equal(boardTitle({ ...board, name: null }), "dk");
  assert.equal(boardTitle({ ...board, name: null, model: null }), "STLINK");
  assert.equal(boardTitle({ ...board, name: null, model: null, product: null }), "Not detected");
});
