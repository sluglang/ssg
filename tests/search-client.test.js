const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const source = fs.readFileSync(new URL("../assets/search.js", `file://${__filename}`), "utf8");

class Element {
  constructor(tag = "div") { this.tag = tag; this.children = []; this.events = {}; this.dataset = {}; this.value = ""; this.text = ""; }
  set textContent(value) { this.text = value; this.children = []; }
  get textContent() { return this.text + this.children.map(child => child.textContent).join(""); }
  set innerHTML(_) { throw new Error("Search must never insert HTML"); }
  append(...children) { this.children.push(...children); }
  contains(target) { return target === this || this.children.some(child => child.contains(target)); }
  replaceChildren(...children) { this.text = ""; this.children = children; }
  addEventListener(event, handler) { this.events[event] = handler; }
  focus() { this.onfocus?.(this); }
  blur() { this.blurred = true; }
  select() { this.selected = true; }
  click() { this.clicked = true; }
}
const flush = () => new Promise(resolve => setImmediate(resolve));
const page = (url, title, text = "body", description = "") => ({url, title, text, description, headings: []});
const response = pages => ({ok: true, headers: {get: () => null}, text: async () => JSON.stringify({version: 1, pages})});
function setup(fetcher, path = "/docs/search.json") {
  const form = new Element("form");
  const input = new Element("input");
  const status = new Element("p");
  const results = new Element("ol");
  input.tagName = "INPUT";
  form.append(input, status, results);
  form.dataset.index = path;
  const selectors = {"input[name=q]": input, "[data-search-status]": status, "[data-search-results]": results};
  form.querySelector = selector => selectors[selector];
  let calls = 0;
  const timers = new Map(); let counter = 0;
  const document = {querySelectorAll: () => [form], createElement: tag => new Element(tag),
    events: {}, addEventListener(event, handler) { this.events[event] = handler; }};
  const context = vm.createContext({
    document,
    window: {location: {href: "https://example.test/docs/guide/", origin: "https://example.test"}},
    fetch: (...args) => { calls++; return fetcher(...args); },
    URL, AbortController, TextEncoder,
    setTimeout: (callback, delay) => { timers.set(++counter, {callback, delay}); return counter; },
    clearTimeout: id => timers.delete(id),
  });
  vm.runInContext(source, context);
  let focused = null;
  const focus = target => { focused = target; document.events.focusin({target}); };
  const watch = node => { node.onfocus = focus; node.children.forEach(watch); };
  // Press a key on the focused element, as the form or else the page sees it.
  const press = (key, {target = focused, ...modifiers} = {}) => {
    watch(form);
    const event = {key, target, ...modifiers, defaultPrevented: false,
      preventDefault() { this.defaultPrevented = true; }};
    if (target && form.contains(target)) form.events.keydown(event);
    document.events.keydown(event);
    return event;
  };
  return {press, focused: () => focused,input, status, results, calls: () => calls,
    isOpen: () => form.dataset.searchOpen === "true",
    focus: target => document.events.focusin({target}),
    pointerDown: target => document.events.pointerdown({target}),
    click: () => document.events.click(),
    blur: () => form.events.focusout?.({relatedTarget: null}),
    key: key => form.events.keydown({key, target: input, preventDefault() {}}),
    submit: async query => { input.value = query; let prevented = false; form.events.submit({preventDefault: () => { prevented = true; }}); assert.ok(prevented); await flush(); },
    type: query => { input.value = query; input.events.input(); },
    debounce: async () => { for (const [id, timer] of [...timers]) if (timer.delay === 150) { timers.delete(id); timer.callback(); } await flush(); },
  };
}

test("empty query does not fetch; multiword matching ranks titles and uses safe text", async () => {
  const app = setup(async (url, options) => {
    assert.equal(url, "https://example.test/docs/search.json");
    assert.equal(options.credentials, "same-origin");
    return response([
      page("/docs/body/", "Other", "Slug matching guide"),
      page("/docs/title/", "Slug Guide", "body", "<img src=x>"),
      page("/docs/partial/", "Slug only"),
    ]);
  });
  assert.equal(app.calls(), 0);
  await app.submit("  "); assert.equal(app.calls(), 0);
  await app.submit("SLUG guide");
  assert.equal(app.status.textContent, "2 results.");
  assert.equal(app.results.children[0].children[0].href, "/docs/title/");
  assert.equal(app.results.children[0].children[1].textContent, "<img src=x>");
  await app.submit("not found"); assert.equal(app.status.textContent, "No results found.");
  assert.equal(app.calls(), 1, "successful index load is reused");
});

test("results are capped and score ties follow index order", async () => {
  const pages = Array.from({length: 25}, (_, index) => page(`/docs/${String(25 - index).padStart(2, "0")}/`, "Common"));
  const app = setup(async () => response(pages));
  await app.submit("common");
  assert.equal(app.results.children.length, 20);
  assert.equal(app.results.children[0].children[0].href, "/docs/25/");
  assert.equal(app.status.textContent, "25 results; showing up to 20 in each group.");
});

test("failed requests can be retried and clear obsolete results", async () => {
  let attempt = 0;
  const app = setup(async () => ++attempt === 1 ? {ok: false} : response([page("/docs/ok/", "Retry")]));
  await app.submit("retry"); assert.match(app.status.textContent, /Search unavailable/);
  assert.equal(app.results.children.length, 0);
  await app.submit("retry"); assert.equal(app.status.textContent, "1 result.");
  assert.equal(app.calls(), 2);
});

test("stale requests cannot overwrite a newer query", async () => {
  let resolve;
  const app = setup(() => new Promise(done => { resolve = done; }));
  await app.submit("old");
  assert.equal(app.status.textContent, "Searching…");
  await app.submit("new");
  resolve(response([page("/docs/old/", "Old"), page("/docs/new/", "New")]));
  await flush();
  assert.equal(app.calls(), 1);
  assert.equal(app.results.children.length, 1);
  assert.equal(app.results.children[0].children[0].href, "/docs/new/");
});

test("input debounce and clearing invalidate pending queries", async () => {
  let resolve;
  const app = setup(() => new Promise(done => { resolve = done; }));
  app.type("first"); app.type("last");
  assert.equal(app.calls(), 0);
  await app.debounce(); assert.equal(app.calls(), 1);
  app.type(""); await app.debounce();
  resolve(response([page("/docs/last/", "Last")])); await flush();
  assert.equal(app.results.children.length, 0);
  assert.equal(app.status.textContent, "Enter a search term.");
});

test("external index locations and unsafe result URLs are rejected", async () => {
  const external = setup(async () => { throw new Error("must not fetch externally"); }, "https://other.test/search.json");
  await external.submit("term"); assert.equal(external.calls(), 0); assert.match(external.status.textContent, /unavailable/);
  for (const url of ["javascript:alert(1)", "//other.test/", "/\\other.test/", "/bad\npath"]) {
    const app = setup(async () => response([page(url, "Term")]));
    await app.submit("term"); assert.equal(app.results.children.length, 0); assert.match(app.status.textContent, /unavailable/);
  }
});

test("version, malformed JSON, and declared byte limits are checked", async () => {
  const bodies = ["not JSON", '{"version":2,"pages":[]}', '{"version":1,"pages":[{}]}'];
  for (const body of bodies) {
    const app = setup(async () => ({ok: true, headers: {get: () => null}, text: async () => body}));
    await app.submit("term"); assert.match(app.status.textContent, /unavailable/);
  }
  let bodyRead = false;
  const app = setup(async () => ({ok: true, headers: {get: () => "5242881"}, text: async () => { bodyRead = true; return "{}"; }}));
  await app.submit("term"); assert.match(app.status.textContent, /unavailable/);
  assert.equal(bodyRead, false);
});

test("Unicode case matching and HTML-like titles remain literal", async () => {
  const app = setup(async () => response([page("/docs/unicode/", "CAFÉ <script>alert(1)</script>", "Emoji 😀")]));
  await app.submit("café");
  assert.equal(app.results.children[0].children[0].textContent, "CAFÉ <script>alert(1)</script>");
  assert.equal(app.status.textContent, "1 result.");
});

test("result links remain visible through pointer activation when the input blurs", async () => {
  const app = setup(async () => response([page("/docs/guide/", "Guide")]));
  app.focus(app.input);
  await app.submit("guide");
  const link = app.results.children[0].children[0];
  app.pointerDown(link);
  app.blur(); // Some browsers do not focus links on mouse/touch activation.
  app.focus(new Element("body"));
  assert.ok(app.isOpen(), "blur must not hide the pressed link before native activation");
  assert.equal(link.href, "/docs/guide/");
  assert.equal(link.events.click, undefined, "ordinary and modified clicks retain native navigation");
  assert.equal(link.events.pointerdown, undefined, "activation must not be cancelled to retain focus");
  app.click();
  assert.ok(app.isOpen(), "click listeners must leave the link present for default navigation");
  app.pointerDown(new Element("main"));
  assert.equal(app.isOpen(), false, "outside pointer interaction dismisses results");
});

test("keyboard focus, Escape, and outside focus dismiss search without stale requests reopening it", async () => {
  let resolve;
  const app = setup(() => new Promise(done => { resolve = done; }));
  app.focus(app.input);
  assert.ok(app.isOpen());
  await app.submit("guide");
  app.focus(new Element("a"));
  assert.equal(app.isOpen(), false);
  resolve(response([page("/docs/guide/", "Guide")]));
  await flush();
  assert.equal(app.isOpen(), false, "a pending search does not reopen dismissed results");
  app.focus(app.input);
  const link = app.results.children[0].children[0];
  app.focus(link);
  assert.ok(app.isOpen(), "tabbing from the input to a result keeps results visible");
  app.key("Escape");
  assert.equal(app.isOpen(), false);
  app.type("another query");
  assert.ok(app.isOpen(), "typing reopens search after Escape");
});

const urls = app => app.results.children.map(item => item.children[0].href);

test("secondary sections collect behind a disclosure, after the other results", async () => {
  const decision = (url, title, extra = {}) => ({...page(url, title), section: "Decisions", secondary: true, ...extra});
  const app = setup(async () => response([
    decision("/decisions/old/", "Match old", {last: true}),
    decision("/decisions/new/", "Match new"),
    {...page("/language/", "Guide", "match arms"), section: "Language"},
  ]));
  await app.submit("match");
  const [first, more] = app.results.children;
  assert.equal(first.children[0].href, "/language/");
  assert.equal(first.children[1].textContent, "Language");
  const [summary, list] = more.children[0].children;
  assert.equal(summary.textContent, "2 results in Decisions");
  assert.equal(more.children[0].open, false);
  assert.deepEqual(list.children.map(item => item.children[0].href), ["/decisions/new/", "/decisions/old/"]);
  assert.equal(app.status.textContent, "3 results, 2 of them in Decisions.");
  await app.submit("old");
  assert.equal(app.results.children[0].children[0].open, true, "a lone group starts open");
});

test("whole words outrank letters inside a word, and snippets show the match", async () => {
  const app = setup(async () => response([
    page("/inside/", "Constructor"),
    page("/word/", "Structs"),
    page("/far/", "Other", `Other ${"destructure ".repeat(20)}struct fields`),
  ]));
  await app.submit("struct");
  assert.deepEqual(urls(app), ["/word/", "/inside/", "/far/"]);
  const summary = app.results.children[2].children[1].textContent;
  assert.ok(summary.startsWith("…") && summary.includes("struct fields"), "a whole word places the excerpt: " + summary);
  await app.submit("(.*");
  assert.equal(app.status.textContent, "No results found.");
});

test("slash focuses search unless the reader is typing", () => {
  const app = setup(async () => response([]));
  for (const extra of [{ctrlKey: true}, {metaKey: true}, {target: app.input}, {target: {tagName: "TEXTAREA"}}, {target: {isContentEditable: true}}]) {
    assert.equal(app.press("/", {target: null, ...extra}).defaultPrevented, false, JSON.stringify(extra));
  }
  assert.equal(app.focused(), null);
  assert.ok(app.press("/", {target: {tagName: "BODY"}}).defaultPrevented);
  assert.ok(app.input.selected && app.isOpen());
});

test("arrows walk the results and Enter follows the first", async () => {
  const app = setup(async () => response([
    page("/one/", "Term one"), page("/two/", "Term two"),
    {...page("/record/", "Term record"), section: "Decisions", secondary: true},
  ]));
  app.input.focus();
  await app.submit("term");
  const [one, two, more] = app.results.children;
  const [summary, list] = more.children[0].children;
  app.press("ArrowDown", {target: app.input});
  assert.equal(app.focused(), one.children[0]);
  app.press("ArrowDown"); app.press("ArrowDown");
  assert.equal(app.focused(), summary);
  app.press("ArrowDown");
  assert.equal(app.focused(), summary, "a closed group is one stop, and the last");
  more.children[0].open = true;
  app.press("ArrowDown");
  assert.equal(app.focused(), list.children[0].children[0]);
  app.press("ArrowUp"); app.press("ArrowUp");
  assert.equal(app.focused(), two.children[0]);
  app.press("x");
  assert.equal(app.focused(), app.input, "typing returns to the query");
  app.press("ArrowDown"); app.press("ArrowUp");
  assert.equal(app.focused(), app.input);
  assert.ok(app.press("Enter").defaultPrevented);
  assert.ok(one.children[0].clicked);
  app.input.value = "term two";
  assert.equal(app.press("Enter").defaultPrevented, false, "stale results leave Enter to search");
});

test("Escape cancels from the query or a result, and slash resumes", async () => {
  const app = setup(async () => response([page("/one/", "Term")]));
  app.input.focus();
  await app.submit("term");
  app.press("ArrowDown", {target: app.input});
  const link = app.focused();
  assert.ok(app.press("Escape").defaultPrevented);
  assert.ok(link.blurred);
  assert.equal(app.isOpen(), false);
  app.input.focus();
  app.press("Escape");
  assert.ok(app.input.blurred);
  assert.equal(app.isOpen(), false);
  app.press("/", {target: {tagName: "BODY"}});
  assert.ok(app.isOpen());
  assert.equal(app.results.children.length, 1, "the last results are still there");
});
