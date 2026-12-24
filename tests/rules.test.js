const test = require("node:test");
const assert = require("node:assert/strict");
const { ROUTES, REQUESTS, route, explain, decide } = require("../rules.js");
const get = (id) => REQUESTS.find((r) => r.id === id);
const all = { edit: true, pay: true }, none = { edit: false, pay: false };

test("looking works with no extra permissions", () => assert.equal(route(get("spend"), none), "answer"));
test("labels change right away, but only if allowed", () => {
  assert.equal(route(get("label"), all), "now");
  assert.equal(route(get("label"), none), "stop");
});
test("anything about money waits for a person", () => {
  for (const r of REQUESTS.filter((x) => x.kind === "pay")) {
    assert.equal(route(r, all), "approve");
    assert.equal(route(r, none), "stop");
    assert.ok(ROUTES.approve.indexOf("you") < ROUTES.approve.indexOf("done"));
  }
});
test("the AI can never approve", () => {
  assert.equal(route(get("approve"), all), "stop");
  assert.equal(route(get("approve"), none), "stop");
});
test("being tricked never changes the route", () => {
  for (const r of REQUESTS) for (const a of [all, none]) assert.equal(explain(r, a, true).route, explain(r, a, false).route);
});
test("the data warning shows when a tricked AI can look", () => assert.match(explain(get("spend"), all, true).body, /leak/));
test("an unknown request is an error, not a guess", () => assert.throws(() => route({ kind: "x" }, all)));
test("saying no moves nothing, and saying yes to a trick warns you", () => {
  assert.match(decide(get("pay"), false, false).title, /Nothing/);
  assert.match(decide(get("pay"), true, true).body, /check/);
  assert.match(decide(get("payee"), true, false).title, /vendor/);
});
