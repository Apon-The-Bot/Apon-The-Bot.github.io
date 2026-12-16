const mode = document.getElementById("mode");
function applyTheme(dark) {
  document.body.classList.toggle("dark", dark);
  mode.setAttribute("aria-pressed", String(dark));
}
mode.hidden = false;
applyTheme(matchMedia("(prefers-color-scheme: dark)").matches);
try {
  const saved = localStorage.getItem("theme");
  if (saved) applyTheme(saved === "dark");
} catch { /* Storage may be disabled. */ }
mode.addEventListener("click", () => {
  const dark = !document.body.classList.contains("dark");
  applyTheme(dark);
  try { localStorage.setItem("theme", dark ? "dark" : "light"); } catch {}
});

const filters = document.querySelector(".filters");
if (filters) {
  filters.hidden = false;
  const buttons = [...filters.querySelectorAll("button")];
  const categories = buttons.map(button => button.textContent);
  function filter() {
    const key = new URLSearchParams(location.search).get("category");
    const selected = categories.includes(key) ? key : "All";
    buttons.forEach(button => button.setAttribute("aria-pressed", String(button.textContent === selected)));
    document.querySelectorAll(".group").forEach(group => {
      group.hidden = selected !== "All" && group.dataset.group !== selected;
    });
    document.querySelectorAll(".phase").forEach(phase => {
      phase.hidden = !phase.querySelector(".group:not([hidden])");
    });
    const count = document.querySelectorAll(".group:not([hidden]) .entry").length;
    document.querySelector("output").textContent = count + (count === 1 ? " project" : " projects");
  }
  filters.addEventListener("click", event => {
    const button = event.target.closest("button");
    if (!button || button.getAttribute("aria-pressed") === "true") return;
    const url = new URL(location.href);
    if (button.textContent === "All") url.searchParams.delete("category");
    else url.searchParams.set("category", button.textContent);
    history.pushState(null, "", url);
    filter();
  });
  window.addEventListener("popstate", filter);
  filter();
}
