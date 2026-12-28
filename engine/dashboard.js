"use strict";
const $ = (id) => document.getElementById(id);
const data = JSON.parse($("payload").textContent);
const groups = data.groups,
  all = groups.flatMap((g) => g.options),
  anchor = all.find((v) => v.anchor);
const storage = "emoji-studio-" + data.name + "-" + data.key;
let blind = false,
  showPicks = true,
  votes = {},
  notes = {},
  overall = "",
  dark = false;
const el = (tag, text = "", cls = "") => {
  let e = document.createElement(tag);
  e.textContent = text;
  e.className = cls;
  return e;
};
const image = (v, size, source = false) => {
  const i = new Image(size, size);
  i.alt = "Reaction";
  i.src = source && v.source ? v.source : v.image;
  return i;
};
const tag = (t, c = "") => el("span", t, "tag " + c);
const label = (v) =>
  v.version <= 26 ? String.fromCharCode(64 + v.version) : "v" + v.version;
const picked = (g) => g.options.find((o) => o.pick);
const primary = (g) => g.options.find((o) => o.id === g.primary);
const title = data.name
  .split("-")
  .map((x) => x[0].toUpperCase() + x.slice(1))
  .join(" ");
const holds = all.filter((v) => v.row.holds.length).length;
const reviewFlags = (v) =>
  v.row.flags.filter(
    (f) =>
      ![
        "Partial face marks",
        "Pose review",
        "Compare visible features with a pose peer",
      ].includes(f),
  );
const flagged = all.filter((v) => reviewFlags(v).length).length;
const count = groups.filter((g) => g.options.length).length;
const num = (x) => (x == null ? "—" : x.toFixed(1));
const shift = (x) =>
  x == null ? "" : " (" + (x > 0 ? "+" : "") + (x * 100).toFixed(1) + "%)";
function details(title) {
  let d = el("details");
  d.append(el("summary", title));
  return d;
}
let viewing;
function inspect(g, v) {
  viewing = { g, v };
  const marked = $("compare").classList.contains("marked");
  $("caption").textContent =
    (blind ? "Candidate" : g.name) +
    " · " +
    label(v) +
    (v.source && !marked ? " · Source" : " · 128 px proof");
  $("compare").replaceChildren();
  for (const o of new Set([v, anchor].filter(Boolean))) {
    let f = el("figure", "", "tile" + (dark ? " dark" : ""));
    let layer = el("div", "", "layer");
    layer.append(image(o, 490, !marked));
    if (o.box) {
      let [x, y, u, w] = o.box,
        rect = el("span", "", "cue");
      Object.assign(rect.style, {
        left: x / 1.28 + "%",
        top: y / 1.28 + "%",
        width: (u - x) / 1.28 + "%",
        height: (w - y) / 1.28 + "%",
      });
      layer.append(rect);
    }
    for (let [name, [x, y]] of Object.entries(o.marks)) {
      let dot = el("span", "", "point");
      dot.title = name;
      dot.style.left = x / 1.28 + "%";
      dot.style.top = y / 1.28 + "%";
      layer.append(dot);
    }
    f.append(
      layer,
      el(
        "figcaption",
        o === v
          ? "Candidate " + label(o)
          : data.approved
            ? "Anchor"
            : "Study reference",
      ),
    );
    $("compare").append(f);
  }
  if (!$("modal").open) $("modal").showModal();
}
$("markers").onclick = () => {
  $("markers").setAttribute(
    "aria-pressed",
    $("compare").classList.toggle("marked"),
  );
  inspect(viewing.g, viewing.v);
};
$("close").onclick = () => $("modal").close();
$("backdrop").onclick = () => {
  dark = !dark;
  for (let f of $("compare").children) f.classList.toggle("dark", dark);
};
function evidence(v) {
  const r = v.row;
  const d = details("Measurements & review");
  d.append(
    el("h3", "Measured on the proof"),
    el(
      "p",
      v.pose +
        " · " +
        (r.bytes / 1024).toFixed(1) +
        " KiB · " +
        r.opacity_pct +
        "% alpha coverage",
    ),
    el("p", "Padding ↑ → ↓ ←   " + (r.padding_TRBL || []).join(" / ") + " px"),
    el(
      "p",
      "Cheeks " +
        num(r.face_px) +
        " px" +
        shift(r.face_px_shift) +
        " · Eyes " +
        num(r.eye_px) +
        " px · Head " +
        num(r.head_px) +
        " px",
    ),
    el("p", "Cue at 16 / 20 / 24 / 32 px"),
    el(
      "small",
      [16, 20, 24, 32].map((z) => r["cue_" + z] || "—").join("  ·  "),
    ),
  );
  let sw = el("p", "Color difference ΔE  ");
  for (let field of ["hair", "skin", "fabric"]) {
    if (!r[field]) continue;
    let chip = el("span", "", "swatch");
    chip.style.backgroundColor = r[field];
    chip.title = field + " " + r[field];
    sw.append(chip, document.createTextNode(num(r[field + "_delta"])));
  }
  if (sw.children.length) d.append(sw);
  d.append(el("small", "Changes use the reference. A dash means unavailable."));
  if (r.flags.length)
    d.append(el("p", "Inspect · " + r.flags.join(" · "), "notes"));
  if (r.unmeasured)
    d.append(
      el(
        "p",
        "Unmeasured · " +
          r.unmeasured.map((s) => s.replaceAll("_", " ")).join(", "),
      ),
    );
  d.append(
    el("h3", "Reviewer observations"),
    el("p", "Identity · " + (r.likeness || "Pending")),
    el("p", "Small read · " + (r.observed || "Pending")),
  );
  if (v.notes) d.append(el("p", v.notes));
  if (v.exception && v.exception !== r.observed) d.append(el("p", v.exception));
  if (r.hand_exclusion) d.append(el("small", r.hand_exclusion));
  const raw = details("Landmarks and full audit");
  const pre = el(
    "pre",
    JSON.stringify({ marks: v.marks, box: v.box, ...r }, null, 2),
  );
  pre.style.cssText =
    "white-space:pre-wrap;overflow-wrap:anywhere;font-size:12px";
  raw.append(pre);
  d.append(raw);
  return d;
}
function tile(g, v) {
  const block = el("div", "", "opt"),
    row = el("div", "", "row"),
    tags = el("div", "", "tags");
  if (!blind) {
    if (v.approved) tags.append(tag("Approved"));
    if (showPicks && v.pick) tags.append(tag("Reviewer pick"));
    if (v.row.holds.length) tags.append(tag("Hold", "bad"));
    else if (reviewFlags(v).length)
      tags.append(tag("Inspect " + reviewFlags(v).length, "warn"));
    else if (v.row.flags.length) tags.append(tag("Pose check", "muted"));
    if (
      showPicks &&
      !v.pick &&
      !v.approved &&
      !["keep", "prior approval"].includes(v.row.review_status)
    )
      tags.append(
        tag(
          v.row.review_status === "unreviewed" && v.row.observed
            ? "Alternative"
            : v.row.review_status,
          "muted",
        ),
      );
  }
  row.append(el("b", label(v)), tags);
  let preview = el("div", "", "preview");
  for (let cls of ["tile", "tile dark"]) {
    let side = el("div", "", cls),
      strip = el("div", "", "strip"),
      zoom = el("button", "", "zoom");
    zoom.setAttribute("aria-label", "Inspect " + label(v));
    zoom.append(image(v, +$("size").value));
    zoom.onclick = () => inspect(g, v);
    if (!blind) for (let z of [16, 20, 24, 32]) strip.append(image(v, z));
    side.append(zoom, strip);
    preview.append(side);
  }
  const bottom = el("div", "", "row"),
    choose = el("button", "Vote " + label(v));
  choose.className = "vote";
  choose.dataset.id = v.id;
  choose.onclick = () => {
    if (votes[g.name] === v.id) delete votes[g.name];
    else votes[g.name] = v.id;
    save();
    refresh();
    if ($("filter").value === "open") render();
  };
  bottom.append(choose);
  if (!blind)
    bottom.append(
      el("small", v.row.cue_16 ? v.row.cue_16 + " px cue at 16" : "No cue box"),
    );
  block.append(row, preview, bottom);
  if (!blind) {
    if (v.row.holds.length)
      block.append(el("p", v.row.holds.join(" · "), "notes"));
    block.append(evidence(v));
  }
  return block;
}
function results() {
  return [
    title + " ballot · " + $("progress").textContent + " · r" + data.revision,
    ...groups.map((g, i) => {
      const v = g.options.find((v) => votes[g.name] === v.id),
        pick = picked(g);
      return (
        String(i + 1).padStart(2, "0") +
        " " +
        data.name +
        "-" +
        g.name +
        " = " +
        (v ? label(v) : "Open") +
        (pick ? " (Reviewer " + label(pick) + ")" : "") +
        (notes[g.name] ? " — " + notes[g.name] : "")
      );
    }),
    "Overall — " + (overall || "No additional notes"),
  ].join("\n");
}
function refresh() {
  for (const b of document.querySelectorAll(".vote")) {
    const selected = Object.values(votes).includes(b.dataset.id);
    b.setAttribute("aria-pressed", selected);
    b.closest(".opt").classList.toggle("chosen", selected);
    b.textContent =
      (selected ? "✓ Voted " : "Vote ") +
      label(all.find((v) => v.id === b.dataset.id));
  }
  $("progress").textContent =
    groups.filter((g) => g.options.some((o) => votes[g.name] === o.id)).length +
    " / " +
    count +
    " voted";
  $("result").value = results();
  $("copy").textContent = "Copy votes";
}
function save() {
  try {
    localStorage.setItem(storage, JSON.stringify({ votes, notes, overall }));
    $("storage").textContent =
      "Saved in this browser. Copy your votes to send them.";
  } catch {
    $("storage").textContent =
      "Storage unavailable. Copy votes before closing.";
  }
  $("result").value = results();
  $("copy").textContent = "Copy votes";
}
function near() {
  let z = $("size").value;
  if (z === "128") z = "16";
  $("near").replaceChildren(
    el(
      "p",
      "Mean RGB difference at " +
        z +
        " px. Lower values suggest pairs to compare visually. Uses approvals, then recommendations, then the newest draft. Votes have no effect.",
    ),
  );
  for (let a of data.pairs.filter((p) => p.size === z)) {
    let r = el("div", "", "row"),
      m = el("div", "", "mini " + a.theme),
      s = el("div", "", "strip");
    for (let n of [a.first, a.second])
      s.append(image(primary(groups.find((g) => g.name === n)), +z));
    m.append(s);
    r.append(
      m,
      el("b", a.first + " / " + a.second),
      el("small", a.theme + " · " + a.mean_absolute_rgb_difference),
    );
    $("near").append(r);
  }
}
function render() {
  $("list").replaceChildren();
  $("lineup").replaceChildren();
  $("lineup").hidden = blind || !showPicks;
  $("set").hidden = blind || !showPicks || !all.length;
  $("board").replaceChildren();
  for (const cls of ["tile", "tile dark"]) {
    const line = el("div", "", cls),
      stack = el("div", "", "stack");
    for (const g of groups)
      if (primary(g)) stack.append(image(primary(g), +$("size").value));
    line.append(stack);
    $("board").append(line);
  }
  $("pairs").hidden = blind || !showPicks || !data.pairs.length;
  $("recs").disabled = blind;
  $("blind").setAttribute("aria-pressed", blind);
  $("recs").setAttribute("aria-pressed", showPicks);
  $("result").hidden = true;
  let filter = $("filter").value;
  for (let [i, g] of groups.entries()) {
    if (primary(g)) $("lineup").append(image(primary(g), 60));
    if (
      (filter === "open" && (!g.options.length || votes[g.name])) ||
      (filter === "flag" && !g.options.some((v) => reviewFlags(v).length)) ||
      (filter === "hold" && !g.options.some((v) => v.row.holds.length)) ||
      (filter === "missing" && g.options.length)
    )
      continue;
    let card = el("article"),
      order = String(i + 1).padStart(2, "0");
    let h = el("div", "", "row");
    h.append(
      el("h2", blind ? "Reaction " + order : order + "  /  " + g.name),
      el("span", blind ? "" : g.options[0]?.row.intent || "", "muted"),
    );
    card.append(h);
    let opts = el("div", "", "opts");
    for (let v of g.options) opts.append(tile(g, v));
    if (!g.options.length) opts.append(el("p", "Planned · no artwork yet"));
    card.append(opts);
    if (!blind && showPicks && picked(g))
      card.append(
        el("p", "Pick " + label(picked(g)) + "  ·  " + g.reason, "notes"),
      );
    let note = el("textarea");
    note.placeholder = "Optional feedback";
    note.setAttribute("aria-label", "Notes for reaction " + order);
    note.rows = 1;
    note.value = notes[g.name] || "";
    note.oninput = () => {
      notes[g.name] = note.value;
      save();
    };
    card.append(note);
    $("list").append(card);
  }
  if (!$("list").children.length)
    $("list").append(el("p", "No reactions in this view.", "panel"));
  near();
  refresh();
}
$("blind").onclick = () => {
  blind = !blind;
  if (blind) $("size").value = "16";
  else $("size").value = "128";
  render();
};
$("recs").onclick = () => {
  showPicks = !showPicks;
  render();
};
$("filter").onchange = $("size").onchange = render;
$("overall").oninput = () => {
  overall = $("overall").value;
  save();
};
$("clear").onclick = () => {
  if (!confirm("Clear votes and notes for this ballot in this browser?"))
    return;
  votes = {};
  notes = {};
  overall = "";
  $("overall").value = "";
  save();
  render();
};
function reveal() {
  $("result").hidden = false;
  $("result").focus();
  $("result").select();
}
$("text").onclick = () => {
  if ($("result").hidden) reveal();
  else $("result").hidden = true;
};
$("copy").onclick = async () => {
  try {
    await navigator.clipboard.writeText(results());
    $("copy").textContent = "Copied ✓";
  } catch {
    reveal();
    $("copy").textContent = "Select and copy";
  }
};
try {
  const prior = JSON.parse(localStorage.getItem(storage));
  if (prior) {
    votes = prior.votes;
    notes = prior.notes;
    overall = prior.overall;
  }
} catch {}
$("overall").value = overall;
$("title").textContent = title;
$("version").textContent = "LOCAL  /  REVISION " + data.revision;
$("subtitle").textContent =
  groups.length +
  " reactions · " +
  all.length +
  " versions · " +
  (data.approved
    ? "Approved anchor"
    : anchor
      ? "Study reference · Happy A"
      : "No anchor yet");
for (let [n, t] of [
  [all.filter((v) => v.approved).length, "Approved reactions"],
  [holds, "Versions on hold"],
  [flagged, "Specific checks"],
  [groups.length - count, "Missing reactions"],
]) {
  let e = el("div", "", "stat");
  e.append(el("b", n), el("small", t));
  $("stats").append(e);
}
render();
