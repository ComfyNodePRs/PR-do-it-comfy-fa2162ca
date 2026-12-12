// Harness sidebar panel for the ComfyUI frontend: the MCP address, connect commands, and the recipe cards.
// A recipe can be opened on the canvas, so a person can see exactly what an agent runs.
import { app } from "../../scripts/app.js";

const CSS = `
.hz{--y:#fecc15;--edge:#af8705;--ink:#fafafa;--mute:#a3a3a3;--card:#171717;--line:#262626;--bg:#0a0a0a;--cream:#f4ead5;
  font:500 13.5px/1.5 -apple-system,"SF Pro Text",Inter,system-ui,sans-serif;color:var(--ink);padding:14px;display:flex;flex-direction:column;gap:14px;height:100%;overflow:auto;box-sizing:border-box}
.hz *{box-sizing:border-box}
.hz :focus-visible{outline:3px solid #f28b82;outline-offset:2px}
.hz-head{display:flex;align-items:center;gap:10px}
.hz-eyes{display:inline-flex;gap:4px;background:#0a0a0a;border-radius:9px;padding:6px 7px;box-shadow:inset 0 0 0 1px #333}
.hz-eye{width:14px;height:14px;border-radius:50%;background:var(--cream);position:relative;overflow:hidden}
.hz-eye::before{content:"";position:absolute;width:6px;height:6px;border-radius:50%;background:#0a0a0a;left:5px;top:5px}
.hz-eye::after{content:"";position:absolute;left:0;right:0;top:0;height:42%;background:#0a0a0a;border-bottom:1.5px solid #3a3a3a;animation:hz-blink 6s infinite}
@keyframes hz-blink{0%,46%,50%,100%{height:42%}48%{height:100%}}
.hz-word{font:800 20px/1 "Bricolage Grotesque",system-ui,sans-serif;letter-spacing:-.02em}
.hz-sub{color:var(--mute);font-size:12.5px}
.hz-box{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:12px;display:flex;flex-direction:column;gap:8px}
.hz-label{font:600 11px/1 "JetBrains Mono",ui-monospace,monospace;letter-spacing:.12em;text-transform:uppercase;color:var(--mute)}
.hz-code{display:flex;gap:6px;align-items:stretch}
.hz-code code{flex:1;min-width:0;background:#0d0d0d;border:1px solid var(--line);border-radius:10px;padding:8px 10px;font:12px/1.5 "JetBrains Mono",ui-monospace,monospace;color:#e5e5e5;overflow-x:auto;white-space:nowrap}
.hz-code code b{color:var(--y);font-weight:600}
.hz-key{border:0;border-radius:10px;background:var(--y);color:#0a0a0a;font:700 12.5px/1 system-ui,sans-serif;padding:0 12px;min-height:36px;cursor:pointer;box-shadow:inset 0 -4px 0 0 var(--edge);padding-bottom:3px}
.hz-key:hover{filter:brightness(1.05)} .hz-key.flat{background:transparent;color:var(--ink);box-shadow:inset 0 0 0 2px var(--line);padding-bottom:0}
.hz-search{width:100%;min-height:38px;border-radius:10px;border:2px solid var(--line);background:var(--bg);color:var(--ink);padding:0 10px;font:inherit}
.hz-row{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.hz-check{display:flex;gap:6px;align-items:center;color:var(--mute);font-size:12.5px}
.hz-list{display:flex;flex-direction:column;gap:6px}
.hz-item{text-align:left;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:9px 10px;color:var(--ink);cursor:pointer;font:inherit}
.hz-item:hover,.hz-item[aria-expanded="true"]{border-color:var(--edge)}
.hz-item .t{font-weight:700;display:block}
.hz-meta{font:11.5px/1.4 "JetBrains Mono",ui-monospace,monospace;color:var(--mute)}
.hz-pill{display:inline-block;border-radius:99px;padding:1px 7px;font:600 10.5px/1.6 "JetBrains Mono",monospace;background:var(--y);color:#0a0a0a;margin-left:4px}
.hz-pill.off{background:transparent;color:var(--mute);border:1px solid var(--line)}
.hz-card{background:#0d0d0d;border:1px solid var(--line);border-radius:12px;padding:10px;display:flex;flex-direction:column;gap:6px;font-size:12.5px}
.hz-card ul{margin:0;padding-left:16px;color:var(--mute)}
.hz-card code{font-family:"JetBrains Mono",monospace;color:#e5e5e5;overflow-wrap:anywhere}
.hz-warn{color:#f28b82}
`;

const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

async function getJSON(path) {
  const res = await fetch(path);
  if (!res.ok) throw new Error(`${path}: ${res.status}`);
  return res.json();
}

function copyButton(text) {
  const b = document.createElement("button");
  b.className = "hz-key flat";
  b.textContent = "Copy";
  b.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(text);
      b.textContent = "Copied";
    } catch {
      b.textContent = "Select it";
    }
    setTimeout(() => (b.textContent = "Copy"), 1500);
  });
  return b;
}

function codeRow(html, text) {
  const row = document.createElement("div");
  row.className = "hz-code";
  row.innerHTML = `<code>${html}</code>`;
  row.append(copyButton(text));
  return row;
}

async function render(el) {
  if (!document.getElementById("hz-style")) {
    const style = document.createElement("style");
    style.id = "hz-style";
    style.textContent = CSS;
    document.head.append(style);
  }
  el.innerHTML = "";
  const root = document.createElement("div");
  root.className = "hz";
  el.append(root);

  const url = `${location.origin}/harness/mcp`;
  root.innerHTML = `
    <div class="hz-head"><span class="hz-eyes" aria-hidden="true"><span class="hz-eye"></span><span class="hz-eye"></span></span>
      <div><div class="hz-word">harness</div><div class="hz-sub" id="hz-status">Loading…</div></div></div>
    <div class="hz-box" id="hz-connect"><div class="hz-label">Connect an agent</div></div>
    <div class="hz-box"><div class="hz-label">Recipes</div>
      <input class="hz-search" id="hz-q" type="search" placeholder="Search: wan, flux, upscale…" aria-label="Search recipes">
      <label class="hz-check"><input type="checkbox" id="hz-ready" checked> Ready only</label>
      <div class="hz-list" id="hz-list"></div></div>`;
  const connect = root.querySelector("#hz-connect");
  connect.append(codeRow(`<b>${esc(url)}</b>`, url));
  const claude = `claude mcp add --transport http comfyui ${url}`;
  connect.append(codeRow(`<b>claude mcp add</b> --transport http comfyui ${esc(url)}`, claude));

  let index = [];
  try {
    const status = await getJSON("/harness/status");
    root.querySelector("#hz-status").textContent = `v${status.version} · ${status.ready} of ${status.recipes} recipes ready${status.token ? " · token on" : ""}`;
    index = (await getJSON("/harness/recipes")).recipes;
  } catch (e) {
    root.querySelector("#hz-status").innerHTML = `<span class="hz-warn">The harness routes didn't answer. Restart ComfyUI.</span>`;
    return;
  }

  const list = root.querySelector("#hz-list");
  const q = root.querySelector("#hz-q");
  const ready = root.querySelector("#hz-ready");
  const draw = () => {
    const words = q.value.toLowerCase().split(/\s+/).filter(Boolean);
    const rows = index
      .filter((r) => (!ready.checked || r.status === "ready") && words.every((w) => `${r.id} ${r.title} ${r.does}`.toLowerCase().includes(w)))
      .slice(0, 80);
    list.innerHTML = rows
      .map(
        (r) => `<button class="hz-item" data-id="${esc(r.id)}" aria-expanded="false"><span class="t">${esc(r.title)}<span class="hz-pill ${r.status === "ready" ? "" : "off"}">${esc(r.status)}</span></span>
        <span class="hz-meta">${esc(r.does)} · ${r.vramGb ?? "?"} GB VRAM · ${r.diskGb ?? 0} GB files</span></button>`,
      )
      .join("") || `<div class="hz-sub">No recipe matches.</div>`;
  };
  q.addEventListener("input", draw);
  ready.addEventListener("change", draw);
  list.addEventListener("click", async (e) => {
    const item = e.target.closest(".hz-item");
    if (!item) return;
    const open = item.nextElementSibling?.classList.contains("hz-card");
    list.querySelectorAll(".hz-card").forEach((c) => c.remove());
    list.querySelectorAll(".hz-item").forEach((i) => i.setAttribute("aria-expanded", "false"));
    if (open) return;
    item.setAttribute("aria-expanded", "true");
    const card = document.createElement("div");
    card.className = "hz-card";
    card.textContent = "Loading…";
    item.after(card);
    try {
      const c = await getJSON(`/harness/recipes/${encodeURIComponent(item.dataset.id)}`);
      const inputs = Object.entries(c.inputs)
        .map(([k, v]) => `<li><code>${esc(k)}</code>${c.required.includes(k) ? " (required)" : ""}${v.media ? ` · ${esc(v.media)}` : ""}</li>`)
        .join("");
      const models = c.needs.models.map((m) => `<li><code>${esc(m.folder)}/${esc(m.file)}</code> · ${m.sizeGb ?? "?"} GB</li>`).join("");
      card.innerHTML = `<div class="hz-label">Inputs</div><ul>${inputs}</ul>
        <div class="hz-label">Models</div><ul>${models || "<li>none</li>"}</ul>
        <div class="hz-meta">Licence: ${esc(c.licence || "not listed")}</div>
        ${c.notes ? `<div class="hz-meta">${esc(c.notes)}</div>` : ""}
        <div class="hz-row"><button class="hz-key" data-open>Open on canvas</button></div>`;
      card.querySelector("[data-open]").addEventListener("click", async () => {
        const wf = await getJSON(`/harness/recipes/${encodeURIComponent(c.id)}/workflow`);
        await app.loadApiJson(wf, `${c.id}.json`);
      });
    } catch (err) {
      card.innerHTML = `<span class="hz-warn">${esc(err.message)}</span>`;
    }
  });
  draw();
}

app.registerExtension({
  name: "comfyui-harness.panel",
  async setup() {
    const tabs = app.extensionManager?.registerSidebarTab;
    if (!tabs) return; // older frontends: the MCP server works without the panel
    app.extensionManager.registerSidebarTab({
      id: "comfyui-harness",
      icon: "pi pi-eye",
      title: "Harness",
      tooltip: "Harness for ComfyUI: recipes and the MCP address",
      type: "custom",
      render: (el) => {
        render(el);
      },
    });
  },
});
