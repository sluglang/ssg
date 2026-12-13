const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const source = fs.readFileSync(new URL("../themes/slug-docs/assets/nav.js", `file://${__filename}`), "utf8");

function link(href, top) {
  const attributes = {href};
  return {attributes,
    getAttribute: name => attributes[name],
    setAttribute: (name, value) => { attributes[name] = value; },
    removeAttribute: name => { delete attributes[name]; },
    getBoundingClientRect: () => ({top, bottom: top + 20, height: 20}),
  };
}

function setup() {
  const box = () => ({scrollTop: 0, getBoundingClientRect: () => ({top: 100, bottom: 500, height: 400})});
  const active = link("/deep/", 900);
  const sidebar = Object.assign(box(), {querySelector: () => active});
  const links = [link("#one", 100), link("#caf%C3%A9", 140), link("#last", 180)];
  const toc = Object.assign(box(), {querySelectorAll: () => links});
  const tops = {one: 80, "café": 600, last: 900};
  const events = {};
  const window = {scrollY: 0, innerHeight: 800};
  vm.runInNewContext(source, {
    window,
    document: {
      documentElement: {scrollHeight: 3000},
      querySelector: selector => selector === ".docs-sidebar" ? sidebar : toc,
      getElementById: id => id in tops ? {getBoundingClientRect: () => ({top: tops[id]})} : null,
    },
    getComputedStyle: () => ({scrollPaddingTop: "112px"}),
    requestAnimationFrame: callback => callback(),
    addEventListener: (name, callback) => { events[name] = callback; },
  });
  const current = () => links.filter(item => item.attributes["aria-current"]).map(item => item.attributes.href);
  return {sidebar, tops, window, current, scroll: () => events.scroll()};
}

test("the sidebar scrolls its active page into view", () => {
  assert.equal(setup().sidebar.scrollTop, 610);
});

test("the table of contents marks the section being read", () => {
  const app = setup();
  assert.deepEqual(app.current(), ["#one"]);
  app.tops["café"] = 110;
  app.scroll();
  assert.deepEqual(app.current(), ["#caf%C3%A9"]);
  app.window.scrollY = 2200;
  app.scroll();
  assert.deepEqual(app.current(), ["#last"]);
});
