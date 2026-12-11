import assert from "node:assert/strict";
import { test } from "node:test";

import { type Board, boardTitle, groupByHub, namePath, type PortStatus, tagPath } from "./farm.ts";

const BOARD: Board = {
  serial: "A/1 ?",
  port: { hub: "3-6.3", number: 2 },
  name: null,
  model: null,
  product: null,
  tags: [],
};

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
  assert.equal(tagPath(BOARD, "a/b"), "/boards/A%2F1%20%3F/3-6.3/2/tags/a%2Fb");
  assert.equal(namePath(BOARD, "Bench 1/b"), "/boards/A%2F1%20%3F/name/Bench%201%2Fb");
  assert.equal(namePath(BOARD), "/boards/A%2F1%20%3F/name");
});

test("a board is called by its name, then its model, then its probe", () => {
  assert.equal(boardTitle({ ...BOARD, name: "Bench", model: "dk", product: "STLINK" }), "Bench");
  assert.equal(boardTitle({ ...BOARD, model: "dk", product: "STLINK" }), "dk");
  assert.equal(boardTitle({ ...BOARD, product: "STLINK" }), "STLINK");
  assert.equal(boardTitle({ ...BOARD, product: "" }), "Unnamed probe");
  assert.equal(boardTitle(BOARD), "Not detected");
});
