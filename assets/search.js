(() => {
  "use strict";
  const MAX_BYTES = 5 * 1024 * 1024;
  const loads = new Map();
  const localPath = value => typeof value === "string" && value.startsWith("/") &&
    !value.startsWith("//") && !/[\\\u0000-\u0020\u007f]/.test(value);
  const validPage = page => page && localPath(page.url) &&
    ["title", "description", "text"].every(key => typeof page[key] === "string") &&
    Array.isArray(page.headings) && page.headings.every(heading => typeof heading === "string") &&
    ["undefined", "string"].includes(typeof page.section) &&
    ["secondary", "last"].every(key => ["undefined", "boolean"].includes(typeof page[key]));
  const CAP = 20;
  // A whole word, or its plural, counts for twice what the same letters inside
  // another word do.
  const wholeWord = term => new RegExp(
    `(?<![\\p{L}\\p{N}_])${term.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}(?:e?s)?(?![\\p{L}\\p{N}_])`, "u");
  function matcher(term) {
    const word = wholeWord(term);
    return (field, weight) => !field.includes(term) ? 0 : word.test(field) ? weight * 2 : weight;
  }
  // The text around the first match, a whole word if there is one, so that
  // results can be told apart. The title is already shown above it.
  function snippet(page, terms) {
    let text = page.text.replace(/\s+/g, " ");
    if (text.startsWith(`${page.title} `)) text = text.slice(page.title.length + 1);
    const lower = text.toLowerCase();
    const first = positions => positions.filter(at => at >= 0).sort((a, b) => a - b)[0];
    const at = first(terms.map(term => lower.search(wholeWord(term)))) ??
      first(terms.map(term => lower.indexOf(term)));
    if (at === undefined) return Array.from(page.description || text).slice(0, 180).join("");
    let start = Math.max(0, at - 60);
    if (start > 0) start = text.indexOf(" ", start) + 1 || start;
    return (start > 0 ? "…" : "") + Array.from(text.slice(start)).slice(0, 180).join("");
  }
  function result(page, terms) {
    const item = document.createElement("li");
    const link = document.createElement("a");
    link.href = page.url;
    link.textContent = page.title;
    item.append(link);
    if (page.section && page.section !== page.title) {
      const label = document.createElement("span");
      label.className = "search-section";
      label.textContent = page.section;
      item.append(label);
    }
    const summary = document.createElement("p");
    summary.textContent = snippet(page, terms);
    item.append(summary);
    return item;
  }
  // Results from secondary sections, behind a disclosure that says how many.
  const placeName = pages => new Set(pages.map(page => page.section)).size === 1 && pages[0].section
    ? pages[0].section : "other sections";
  function secondaryGroup(pages, terms, open) {
    const item = document.createElement("li");
    item.className = "search-more";
    const details = document.createElement("details");
    details.open = open;
    const summary = document.createElement("summary");
    summary.textContent = `${pages.length} result${pages.length === 1 ? "" : "s"} in ${placeName(pages)}`;
    const list = document.createElement("ol");
    for (const page of pages.slice(0, CAP)) list.append(result(page, terms));
    details.append(summary, list);
    item.append(details);
    return item;
  }
  function load(path) {
    const url = new URL(path, window.location.href);
    if (url.origin !== window.location.origin) return Promise.reject(new Error("External search index"));
    if (!loads.has(url.href)) {
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), 10000);
      const pending = (async () => {
        const response = await fetch(url.href, {credentials: "same-origin", signal: controller.signal});
        if (!response.ok) throw new Error("Search request failed");
        const length = Number(response.headers.get("content-length"));
        if (length > MAX_BYTES) throw new Error("Search index too large");
        const body = await response.text();
        if (new TextEncoder().encode(body).length > MAX_BYTES) throw new Error("Search index too large");
        const index = JSON.parse(body);
        if (index.version !== 1 || !Array.isArray(index.pages) || index.pages.length > 10000 ||
            !index.pages.every(validPage)) throw new Error("Invalid search index");
        return index.pages.map(page => ({...page, fields: [page.title, page.headings.join(" "),
          page.description, page.text].map(text => text.toLowerCase())}));
      })().catch(error => { loads.delete(url.href); throw error; }).finally(() => clearTimeout(timer));
      loads.set(url.href, pending);
    }
    return loads.get(url.href);
  }
  for (const form of document.querySelectorAll("[data-ssg-search]")) {
    if (form.dataset.searchBound) continue;
    form.dataset.searchBound = "true";
    const input = form.querySelector("input[name=q]");
    const status = form.querySelector("[data-search-status]");
    const results = form.querySelector("[data-search-results]");
    const open = value => { form.dataset.searchOpen = String(value); };
    let pointerInside = false;
    open(false);
    // Clicking a link may blur the input without focusing the link. Keep the
    // panel mounted through the native click, including modified/new-tab clicks.
    document.addEventListener("pointerdown", event => {
      pointerInside = form.contains(event.target);
      open(pointerInside);
    });
    document.addEventListener("focusin", event => {
      if (form.contains(event.target)) open(true);
      else if (!pointerInside) open(false);
    });
    document.addEventListener("click", () => { pointerInside = false; });
    document.addEventListener("pointercancel", () => { pointerInside = false; });
    // What the arrow keys step through, top to bottom, skipping a closed group.
    function choices() {
      return Array.from(results.children).flatMap(item => {
        if (item.className !== "search-more") return [item.children[0]];
        const details = item.children[0];
        const [summary, list] = details.children;
        return details.open ? [summary, ...Array.from(list.children, row => row.children[0])] : [summary];
      });
    }
    let shown = "";
    // Results take real focus, so Enter, new-tab shortcuts, and screen readers
    // work on them as on any link.
    form.addEventListener("keydown", event => {
      pointerInside = false;
      if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey && event.key.startsWith("Arrow")) return;
      if (event.key === "Escape") {
        event.preventDefault(); // A search input would clear itself and reopen.
        event.target.blur(); // The query stays, so "/" picks up where this left off.
        open(false);
      } else if (event.key === "ArrowDown" || event.key === "ArrowUp") {
        const list = choices();
        if (!list.length) return;
        event.preventDefault();
        open(true);
        const at = list.indexOf(event.target);
        const next = event.key === "ArrowDown" ? Math.min(at + 1, list.length - 1) : at - 1;
        if (next < 0) input.focus();
        else list[next].focus();
      } else if (event.key === "Enter" && event.target === input && !event.isComposing) {
        // With the results for this text on screen, Enter follows the first.
        const first = choices().find(choice => choice.href);
        if (!first || shown !== input.value) return;
        event.preventDefault();
        first.click();
      } else if (event.target !== input && event.key.length === 1 && event.key !== " ") {
        input.focus(); // Typing from a result goes on into the query.
      }
    });
    document.addEventListener("keydown", event => {
      const target = event.target;
      if (event.key !== "/" || event.defaultPrevented || event.ctrlKey || event.metaKey || event.altKey ||
          target?.isContentEditable || ["INPUT", "TEXTAREA", "SELECT"].includes(target?.tagName)) return;
      event.preventDefault();
      pointerInside = false;
      input.focus();
      input.select();
      open(true);
    });
    let revision = 0;
    let timer;
    async function run() {
      const current = ++revision;
      const value = input.value;
      const query = value.trim().slice(0, 200).toLowerCase();
      shown = "";
      results.replaceChildren();
      if (!query) { status.textContent = "Enter a search term."; return; }
      const terms = query.split(/\s+/).slice(0, 8);
      status.textContent = "Searching…";
      try {
        const pages = await load(form.dataset.index);
        if (current !== revision) return;
        const matches = [];
        const matchers = terms.map(matcher);
        pages.forEach((page, position) => {
          if (!terms.every(term => page.fields.some(field => field.includes(term)))) return;
          const score = matchers.reduce((sum, match) => sum + page.fields.reduce((total, field, i) =>
            total + match(field, [8, 4, 2, 1][i]), 0), page.fields[0] === query ? 32 : 0);
          matches.push({page, score, position});
        });
        matches.sort((a, b) => Boolean(a.page.last) - Boolean(b.page.last) ||
          b.score - a.score || a.position - b.position);
        const main = matches.filter(match => !match.page.secondary).map(match => match.page);
        const secondary = matches.filter(match => match.page.secondary).map(match => match.page);
        for (const page of main.slice(0, CAP)) results.append(result(page, terms));
        if (secondary.length) results.append(secondaryGroup(secondary, terms, main.length === 0));
        const capped = main.length > CAP || secondary.length > CAP;
        const below = main.length && secondary.length ? `, ${secondary.length} of them in ${placeName(secondary)}` : "";
        shown = value;
        status.textContent = matches.length ? `${matches.length} result${matches.length === 1 ? "" : "s"}${below}${capped ? `; showing up to ${CAP} in each group` : ""}.` : "No results found.";
      } catch (error) {
        if (current === revision) status.textContent = "Search unavailable. Please try again.";
      }
    }
    form.addEventListener("submit", event => { event.preventDefault(); open(true); clearTimeout(timer); void run(); });
    input.addEventListener("input", () => { open(true); ++revision; clearTimeout(timer); results.replaceChildren(); timer = setTimeout(run, 150); });
  }
})();
