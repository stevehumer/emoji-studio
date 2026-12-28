"use strict";
const $ = (id) => document.getElementById(id),
  token = document.querySelector("meta[name=session]").content;
const canvas = $("canvas"),
  ctx = canvas.getContext("2d");
let p,
  key,
  rows,
  n,
  info,
  marks,
  art,
  dirty = false,
  planning = false,
  blind = false;
let altMarks = null,
  packages = false,
  box = null,
  corner = null,
  boxing = false,
  planDirty = false;
const option = (el, label, value) => el.add(new Option(label, value));
const image = (url, size) => {
  let i = new Image();
  i.src = url;
  if (size) i.width = i.height = size;
  return i;
};
const el = (tag, text) => {
  let e = document.createElement(tag);
  e.textContent = text;
  return e;
};
const say = (message) => ($("status").textContent = message);
const guard =
  (fn) =>
  async (...args) => {
    try {
      say("");
      await fn(...args);
    } catch (e) {
      say(e.message);
    }
  };
const ready = () =>
  !(dirty || planDirty) || confirm("Discard unsaved review changes?");
const path = (s) => "/" + token + "/" + p.name + "/" + s;
const reactions = () =>
  $("roster")
    .value.trim()
    .split(/[,\s]+/)
    .filter(Boolean);
const data = (file) =>
  new Promise((resolve, reject) => {
    if (!file) return reject(Error("Choose an image first."));
    let r = new FileReader();
    r.onload = () => resolve(r.result);
    r.onerror = () => reject(Error("Cannot read file."));
    r.readAsDataURL(file);
  });
async function api(op, params = {}) {
  const res = await fetch("/api", {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Studio": token },
    body: JSON.stringify({
      op,
      name: p?.name,
      key,
      revision: p?.revision,
      ...params,
    }),
  });
  const x = await res.json();
  if (!res.ok) throw Error(x.error || "Request failed");
  if (x.p) {
    p = x.p;
    rows = x.rows;
    packages = x.packages;
    altMarks = x.alternate;
  }
  return x;
}
async function menu() {
  info = await api("list");
  $("projects").replaceChildren();
  option($("projects"), "Open a friend…", "");
  for (let name of info.names) option($("projects"), name, name);
  if (p) $("projects").value = p.name;
}
function preset() {
  $("roster").value = info.presets[$("preset").value].join(", ");
}
function setup(edit) {
  if (!ready()) return;
  planning = edit;
  dirty = planDirty = false;
  $("setup").hidden = false;
  $("desk").hidden = true;
  $("cancel").hidden = !p;
  $("name").disabled = edit;
  $("name").value = edit ? p.name : "";
  $("photo").parentElement.querySelector("label[for=photo]").hidden = edit;
  $("photo").hidden = edit;
  $("photo").value = "";
  $("brief").value = edit ? p.brief : "";
  if (edit) $("roster").value = p.roster.join(", ");
  else preset();
  $("create").textContent = edit ? "Save plan" : "Create project";
}
$("demo").onclick = guard(async () => {
  if (!ready()) return;
  const name = prompt(
    "Load the 12-reaction Pip study in a new local project. Choose a fresh prefix.",
    "pip-study",
  );
  if (!name) return;
  $("demo").disabled = true;
  try {
    say("Loading Pip’s 24 drawings and checking the proofs…");
    await api("demo", { name, key: null });
    await menu();
    show(p.roster[0], p.study_reference);
    say("Open Review dashboard to compare the pairs. All votes start open.");
  } finally {
    $("demo").disabled = false;
  }
});
$("preset").onchange = preset;
$("plan").onclick = () => setup(true);
$("start").onclick = () => setup(false);
$("cancel").onclick = () => show(n, key);
$("projects").onchange = guard(async () => {
  const name = $("projects").value;
  if (!name || !ready()) {
    $("projects").value = p?.name || "";
    return;
  }
  await api("open", { name });
  show(p.roster[0]);
});
$("create").onclick = guard(async () => {
  const v = { roster: reactions(), brief: $("brief").value };
  if (planning) await api("plan", v);
  else
    await api("new", {
      ...v,
      name: $("name").value.trim(),
      photo: await data($("photo").files[0]),
    });
  await menu();
  show(p.roster[0]);
});
function list(r) {
  return Object.keys(p.items).filter((k) => p.items[k].name === r);
}
function current(r) {
  return p.selections[r] || list(r).slice(-1)[0];
}
function board() {
  const grid = $("gallery");
  grid.replaceChildren();
  for (const r of p.roster) {
    const id = current(r),
      b = el("button", "");
    if (r === n) b.className = "active";
    if (id) b.append(image(path("proof/" + id), Number($("size").value)));
    if (!blind || !id)
      b.append(el("span", (p.selections[r] ? "✓ " : id ? "○ " : "+ ") + r));
    b.onclick = () => {
      if (ready()) {
        show(r);
        $("reaction").scrollIntoView({ block: "start" });
      }
    };
    grid.append(b);
  }
}
$("dark").onclick = () => $("gallery").classList.toggle("dark");
$("blind").onclick = () => {
  blind = !blind;
  board();
  $("blind").textContent = blind ? "Show names" : "Hide names";
};
$("size").onchange = board;
function show(r, id) {
  dirty = planDirty = boxing = false;
  corner = box = null;
  n = r;
  key = id || current(n);
  say("");
  $("setup").hidden = true;
  $("desk").hidden = false;
  $("review").hidden = !key;
  $("progress").textContent =
    Object.keys(p.selections).length + " / " + p.roster.length + " APPROVED";
  $("title").textContent =
    p.name +
    " · " +
    (p.anchor
      ? "Anchor is " + p.items[p.anchor].name
      : "Choose a front-facing anchor");
  $("reaction").textContent = p.name + "-" + n;
  $("downloads").replaceChildren();
  const ver = p.releases.slice(-1)[0];
  if (ver)
    for (let type of packages
      ? ["Share", "Complete", "Slack", "Originals"]
      : ["Slack", "Originals"]) {
      let a = el("a", ver + " · " + type + " ZIP");
      a.href = path(type + "/" + ver);
      a.download = p.name + "-" + type + ".zip";
      $("downloads").append(a);
    }
  $("dashboard").href = path("dashboard");
  $("pairs").href = path("pairs.csv");
  $("pairs").download = p.name + "-pairs.csv";
  $("csv").href = path("report.csv");
  $("csv").download = p.name + "-review.csv";
  refreshPlan();
  board();
  $("versions").replaceChildren();
  $("text").hidden = true;
  for (const v of list(n)) {
    let b = el(
      "button",
      "v" + p.items[v].version + (p.selections[n] === v ? " ✓" : ""),
    );
    b.prepend(image(path("proof/" + v), 52));
    if (v === key) b.className = "active";
    b.onclick = () => {
      if (ready()) show(n, v);
    };
    $("versions").append(b);
  }
  $("source").value = $("proof").value = $("frame").value = "";
  $("import").open = !key;
  if (!key) return;
  let i = p.items[key],
    row = rows[key];
  showReview(i, row);
  $("version").textContent = n + " · v" + i.version;
  $("original").href = path("source/" + key);
  $("unselect").hidden = p.selections[n] !== key || key === p.anchor;
  for (let f of ["pose", "notes", "limbs"]) $(f).value = i[f];
  $("advanced").open = ["arms", "hands"].includes(i.limbs);
  $("anatomy").value = JSON.stringify(i.anatomy, null, 2);
  $("issues").textContent =
    [
      ...row.holds.map((t) => "Hold · " + t),
      ...row.flags.map((t) => "Inspect · " + t),
    ].join(" / ") || "No automated flags. Check likeness and gesture.";
  $("metrics").textContent = JSON.stringify(row, null, 2);
  $("peer").replaceChildren();
  option($("peer"), "Choose a peer", "");
  for (let [k, x] of Object.entries(p.items))
    if (k !== key) option($("peer"), x.name + " v" + x.version, k);
  $("peer").value =
    p.selections[p.plans?.[n]?.peer] ||
    (p.selections[n] !== key && p.selections[n]) ||
    list(n)
      .filter((k) => k !== key)
      .slice(-1)[0] ||
    Object.values(p.selections).find((k) => k !== p.anchor && k !== key) ||
    "";
  marks = structuredClone(i.marks);
  $("aligned").hidden = true;
  refs();
  $("strips").replaceChildren();
  for (let tone of ["strip", "strip dark"]) {
    let strip = el("div", "");
    strip.className = tone;
    for (let z of [32, 24, 20, 16])
      strip.append(image(path("proof/" + key), z));
    $("strips").append(strip);
  }
  $("high").checked = false;
  setArt();
  ctx.clearRect(0, 0, 768, 768);
  markers();
}
function setArt() {
  art = image(path(($("high").checked ? "source/" : "proof/") + key));
  art.onload = draw;
}
$("high").onchange = setArt;
const angles = {
  unknown: "Unspecified", front: "Front", "turn-left": "Turn left",
  "turn-right": "Turn right", "profile-left": "Left profile",
  "profile-right": "Right profile", up: "Up", down: "Down", multiple: "Several views",
};
const kinds = {photo: "Photo", illustration: "Illustration", sheet: "Sheet", render: "Render"};
function choices(input, labels, selected) {
  input.replaceChildren();
  for (const [id, label] of Object.entries(labels)) option(input, label, id);
  input.value = selected;
  return input;
}
choices($("kind"), kinds, "photo");
choices($("angle"), angles, "unknown");
choices($("target"), angles, "unknown");
$("target").remove($("target").options.length - 1);
function views() {
  return [{role: "Primary", file: p.photo, ...p.primary_view}, ...(p.photos || [])]
    .map((x, i) => ({angle: "unknown", kind: "photo", ...x, index: i}));
}
function matching() {
  const target = $("target").value;
  return views().filter(x => target !== "unknown" && x.angle === target);
}
function describeView() {
  const target = $("target").value;
  if (target === "unknown") return "";
  const hits = matching();
  return angles[target] + " · " + (!hits.length
    ? "No exact view. Check sheets manually and keep hidden features uncertain."
    : hits.map(x => "View " + x.index + " (" + kinds[x.kind] + ")").join(", ") +
      (hits.some(x => x.kind === "photo") ? "" : " · Check likeness against the primary reference."));
}
function identityControls() {
  $("traits").replaceChildren();
  for (const [name, t] of Object.entries(p.traits || {})) {
    const b = el("button", t.status.toUpperCase() + " · " + name + " · " + t.detail);
    b.onclick = () => {
      $("trait").value = name;
      $("confidence").value = t.status;
      $("detail").value = t.detail;
    };
    $("traits").append(b);
  }
  $("trait").value = $("detail").value = "";
  $("confidence").value = "uncertain";
  $("photos").replaceChildren();
  for (const x of views()) {
    const f = el("figure", "");
    const kind = choices(el("select", ""), kinds, x.kind);
    const angle = choices(el("select", ""), angles, x.angle);
    kind.setAttribute("aria-label", "Source for view " + x.index);
    angle.setAttribute("aria-label", "Direction for view " + x.index);
    const save = el("button", "Update view");
    save.onclick = guard(async () => {
      clean();
      await api("view", {index: x.index, angle: angle.value, kind: kind.value});
      show(n, key);
      say("View updated.");
    });
    f.append(image(path(x.index ? "photo/" + (x.index - 1) : "reference")),
      el("figcaption", "View " + x.index + " · " + x.role), kind, angle, save);
    $("photos").append(f);
  }
}
$("saveTrait").onclick = guard(async () => {
  clean();
  await api("trait", {trait: $("trait").value, status: $("confidence").value, detail: $("detail").value});
  show(n, key);
  say("Identity note saved.");
});
$("target").onchange = () => {
  $("viewMatch").textContent = describeView();
  if (key) refs();
};
function refs() {
  $("references").replaceChildren();
  $("aligned").replaceChildren();
  for (let [title, k] of [
    ["Primary", null],
    ["Anchor", p.anchor],
    ["Peer", $("peer").value],
  ]) {
    const f = el("figure", "");
    const im =
      title === "Primary"
        ? image(path("reference"))
        : k
          ? image(path("proof/" + k))
          : null;
    if (im) f.append(im);
    f.append(el("figcaption", title));
    $("references").append(f);
  }
  if (p.secondary_reference) {
    const f = el("figure", "");
    f.append(
      image(path("alternate")),
      el("figcaption", p.secondary_reference.label),
    );
    $("references").append(f);
  }
  for (const x of matching().filter(x => x.index)) {
    const f = el("figure", "");
    f.append(image(path("photo/" + (x.index - 1))),
      el("figcaption", kinds[x.kind] + " · " + x.role));
    $("references").append(f);
  }
  if ($("aligned").hidden) return;
  for (let k of new Set([
    p.anchor,
    key,
    $("peer").value,
    altMarks ? "@alternate" : null,
  ])) {
    if (!k) continue;
    let m =
      k === "@alternate" ? altMarks : k === key ? marks : p.items[k].marks;
    if (!m.eyeL || !m.eyeR) continue;
    let c = el("canvas", "");
    c.height = c.width = 300;
    const [x, y] = m.eyeL,
      [a, b] = m.eyeR;
    let z = 75 / Math.max(1, Math.hypot(a - x, b - y)),
      cx = (x + a) / 2,
      cy = (y + b) / 2,
      yy = 145,
      how = "eyes";
    if ($("axis").value === "face") {
      if (m.cheekL && m.cheekR && m.nose) {
        z =
          158 /
          Math.max(
            1,
            Math.hypot(m.cheekR[0] - m.cheekL[0], m.cheekR[1] - m.cheekL[1]),
          );
        [cx, cy] = m.nose;
        yy = 177;
        how = "cheeks";
      } else {
        z = 2.32;
        how = "original scale";
      }
    }
    let g = c.getContext("2d"),
      im = image(path(k === "@alternate" ? "alternate" : "proof/" + k));
    im.onload = () => {
      g.translate(150, yy);
      g.rotate(-Math.atan2(b - y, a - x));
      g.scale(z, z);
      g.drawImage(im, -cx, -cy, 128, 128);
    };
    let f = el("figure", "");
    f.append(
      c,
      el(
        "figcaption",
        (k === "@alternate"
          ? p.secondary_reference.label
          : p.items[k].name + " v" + p.items[k].version) +
          " · " +
          how,
      ),
    );
    $("aligned").append(f);
  }
  if (!$("aligned").children.length)
    $("aligned").textContent = "Mark the visible eyes first.";
}
$("peer").onchange = refs;
$("match").onclick = () => {
  $("aligned").hidden = !$("aligned").hidden;
  refs();
};
function markers(next) {
  $("point").replaceChildren();
  for (let [k, label] of Object.entries(info.labels))
    option($("point"), (marks[k] ? "✓ " : "") + label, k);
  $("point").value =
    next || Object.keys(info.labels).find((k) => !marks[k]) || "crown";
}
function draw() {
  if (!art?.naturalWidth) return;
  ctx.clearRect(0, 0, 768, 768);
  ctx.drawImage(art, 0, 0, 768, 768);
  if (box) {
    let [x, y, u, v] = box;
    ctx.strokeStyle = "#12e8b7";
    ctx.lineWidth = 4;
    ctx.strokeRect(x * 6, y * 6, (u - x) * 6, (v - y) * 6);
  }
  for (let [k, [x, y]] of Object.entries(marks)) {
    ctx.beginPath();
    ctx.arc(x * 6, y * 6, k === $("point").value ? 8 : 5, 0, Math.PI * 2);
    ctx.strokeStyle = "#101820";
    ctx.lineWidth = 2;
    ctx.fillStyle = k === $("point").value ? "#ffcd42" : "#48ffe1";
    ctx.fill();
    ctx.stroke();
  }
}
function coord(e) {
  const r = canvas.getBoundingClientRect();
  return [(e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height].map(
    (x) => Math.min(127.99, Math.max(0, Math.round(x * 12800) / 100)),
  );
}
canvas.onmousemove = (e) =>
  ($("coords").textContent = "Proof coordinates   " + coord(e).join(", "));
canvas.onclick = (e) => {
  if (!art?.naturalWidth) return;
  if (boxing) {
    let [x, y] = coord(e);
    if (!corner) {
      corner = [x, y];
      $("box").textContent = "Click opposite corner";
      return;
    }
    let [u, v] = corner;
    box = [Math.min(x, u), Math.min(y, v), Math.max(x, u), Math.max(y, v)];
    corner = null;
    boxing = false;
    dirty = true;
    cueSize();
    draw();
    return;
  }
  let a = $("point").value;
  marks[a] = coord(e);
  dirty = true;
  markers();
  draw();
  refs();
};
$("point").onchange = draw;
$("erase").onclick = () => {
  let k = $("point").value;
  delete marks[k];
  dirty = true;
  markers(k);
  draw();
  refs();
};
for (let f of ["pose", "limbs", "anatomy", "notes"])
  $(f).oninput = () => {
    dirty = true;
    if (f === "limbs")
      $("advanced").open = ["arms", "hands"].includes($("limbs").value);
  };
$("excluded").onclick = () => {
  if (
    $("anatomy").value.trim() !== "{}" &&
    !confirm("Replace the current anatomy entry?")
  )
    return;
  let a = {
    arms: [{ side: "right", basis: "", exclusion: "", bend_expected: false }],
  };
  if ($("limbs").value === "hands") a.hand_exclusion = "";
  $("anatomy").value = JSON.stringify(a, null, 2);
  dirty = true;
};
$("prompt").onclick = () => {
  const text = $("text");
  text.hidden = false;
  const add = [
    "Show emotion through posture and facial expression.",
    "One bold accent. Keep it clear of his or her face.",
    "Oversize one physical prop. Trace the grip and keep its silhouette distinct.",
    "One impossible situation. Use a simple silhouette and anatomically grounded action.",
  ];
  const r = spec(),
    alt = p.secondary_reference,
    peer = p.selections[r.peer];
  text.value =
    "Draw one original transparent square Slack emoji for " +
    p.name +
    ", reaction “" +
    n +
    "”. " +
    p.brief +
    "\n" +
    (p.anchor
      ? "Use the approved " +
        p.items[p.anchor].name +
        " illustration as the primary identity and rendering reference. Match hair silhouette, brows, natural facial asymmetry, eye and cheek proportions, clothing, palette and line weight. Use the photo to check likeness."
      : "Use the supplied clear portrait. Establish the likeness first in a warm, slightly oversized illustrated portrait with a natural expression and clearly visible eyes, cheeks and chin. Keep distinctive features. Choose a simple repeatable outfit.") +
    "\nMake the reaction readable at 20 px. Preserve a narrow transparent margin all around. Keep props distinct, arms connected, hands correctly oriented and any contact physically plausible. No labels or backgrounds. One image per variation." +
    "\nIntended reply — " +
    (r.meaning || n) +
    ". Main cue — " +
    r.cue +
    ". " +
    add[r.level] +
    " Aim for 40–56 px of the 128 tile for a primary symbol. Keep essential gaps and strokes around 8 px if possible." +
    (alt
      ? "\nWhen appropriate, use " +
        alt.label +
        " for expression. " +
        alt.source
      : "") +
    (peer ? "\nPose peer — art/" + peer + "-source.png" : "") +
    (p.anchor
      ? "\nIdentity — " +
        (p.framed?.[p.anchor]
          ? "frames/" + p.anchor + ".png"
          : "art/" + p.anchor + "-source.png")
      : "") +
    "\n" + describeView() +
    views().map(x => "\nView " + x.index + " · " + x.kind + " · " + angles[x.angle] + " · " + x.file + " · " + x.role).join("") +
    Object.entries(p.traits || {}).map(([name, t]) =>
      "\n" + t.status.toUpperCase() + " · " + name + " · " + t.detail).join("") +
    "\nPreserve confirmed traits. Verify guesses and leave open questions unresolved until checked." +
    ($("notes").value && key ? "\nRevision target: " + $("notes").value : "");
  text.select();
};
$("add").onclick = guard(async () => {
  clean();
  if (!ready()) return;
  let source = await data($("source").files[0]),
    proof;
  const im = image(source);
  await im.decode();
  if ($("proof").files.length) proof = await data($("proof").files[0]);
  else if (im.naturalWidth === 128) proof = source;
  else {
    let c = document.createElement("canvas");
    c.width = c.height = 128;
    let g = c.getContext("2d");
    g.imageSmoothingQuality = "high";
    g.drawImage(im, 1, 1, 126, 126);
    proof = c.toDataURL("image/png");
  }
  let frame = null;
  if ($("frame").files.length) frame = await data($("frame").files[0]);
  else if (!$("proof").files.length && im.naturalWidth >= 512) {
    const c = document.createElement("canvas");
    c.width = c.height = 512;
    let g = c.getContext("2d");
    g.imageSmoothingQuality = "high";
    g.drawImage(im, 4, 4, 504, 504);
    frame = c.toDataURL("image/png");
  }
  const x = await api("add", { reaction: n, source, proof, frame });
  show(n, x.key);
});
$("save").onclick = guard(async () => {
  if (
    dirty &&
    key === p.anchor &&
    !confirm("Changing the anchor will reopen every reaction. Proceed?")
  )
    return;
  if (!dirty && !planDirty) {
    say("No changes to save.");
    return;
  }
  if (planDirty && !dirty) {
    await api("intent", { reaction: n, plan: spec() });
    show(n, key);
    return;
  }
  const form = {
    review: {
      box,
      decision: $("verdict").value,
      identity: $("fit").value,
      read: $("readout").value,
      exception: $("exception").value,
    },
    marks,
    pose: $("pose").value,
    limbs: $("limbs").value,
    notes: $("notes").value,
    anatomy: JSON.parse($("anatomy").value),
  };
  await api("edit", {
    form,
    ...(planDirty ? { reaction: n, plan: spec() } : {}),
  });
  show(n, key);
  say("Review saved. Check the measurements below.");
});
for (let op of ["anchor", "approve", "unselect", "export"])
  $(op).onclick = guard(async () => {
    if (dirty || planDirty) throw Error("Save your changes first.");
    if (
      op === "anchor" &&
      p.anchor &&
      p.anchor !== key &&
      !confirm("Replace the anchor and clear current approvals?")
    )
      return;
    if (
      op === "export" &&
      !confirm(
        "Finished the whole-pack visual review? Create verified local ZIP files?",
      )
    )
      return;
    await api(op === "anchor" ? "approve" : op, { anchor: op === "anchor" });
    show(n, key);
    if (op === "export") {
      window.scrollTo(0, 0);
      say("Verified the release archives. Use the download links below.");
    }
  });
window.onbeforeunload = (e) => {
  if (dirty || planDirty) {
    e.preventDefault();
    e.returnValue = true;
  }
};
guard(async () => {
  await menu();
  for (let k of Object.keys(info.presets)) option($("preset"), k, k);
  preset();
})();
function spec() {
  return {
    cue: $("cue").value.trim(),
    meaning: $("meaning").value.trim(),
    level: +$("level").value,
    peer: $("posePeer").value,
    angle: $("target").value,
  };
}
function refreshPlan() {
  let v = p.plans?.[n] || { meaning: "", cue: "", level: 0, peer: "" };
  $("posePeer").replaceChildren();
  option($("posePeer"), "Choose…", "");
  for (let r of Object.keys(p.selections))
    if (r !== n) option($("posePeer"), r, r);
  for (let a of ["meaning", "cue", "level"]) $(a).value = v[a];
  $("posePeer").value = v.peer;
  $("target").value = v.angle || "unknown";
  $("viewMatch").textContent = describeView();
  $("planCard").open = !v.meaning;
  $("briefLine").textContent = v.meaning
    ? v.meaning + " · " + v.cue + " · level " + v.level
    : "Plan the reaction";
  $("summary").hidden = true;
  $("bio").textContent = p.brief;
  $("coverage").textContent =
    1 +
    (p.photos || []).length +
    " views · " +
    Object.values(p.traits || {}).filter(t => ["ask", "uncertain"].includes(t.status)).length +
    " open questions · " +
    (p.secondary_reference?.label || "No alternate expression") +
    " · " +
    (p.releases.at(-1) || "No release");
  identityControls();
  $("kind").value = "photo";
  $("angle").value = "unknown";
  $("extraPhoto").value = "";
  $("role").value = "";
}
function showReview(i, r) {
  let rev = i.review || {};
  $("duel").hidden = true;
  $("fit").value = rev.identity || "";
  $("readout").value = rev.read || "";
  $("verdict").value = rev.decision || "";
  $("exception").value = rev.exception || "";
  box = i.review ? rev.box : p.prior_cues?.[key];
  $("prior").textContent =
    r.review_status === "prior approval"
      ? "Previously approved. The cue outline is an estimate. Save changes only to reopen this version."
      : r.review_status;
  cueSize();
}
function cueSize() {
  $("box").textContent = "Mark cue on portrait";
  $("cueSize").textContent = box
    ? [16, 20, 24, 32]
        .map(
          (s) =>
            s +
            " px → " +
            (((box[2] - box[0]) * s) / 128).toFixed(1) +
            " × " +
            (((box[3] - box[1]) * s) / 128).toFixed(1),
        )
        .join("   ·   ")
    : "Mark two corners around the main cue, excluding extra space.";
}
$("box").onclick = () => {
  boxing = !boxing;
  corner = null;
  $("box").textContent = boxing ? "Click first corner" : "Mark cue on portrait";
};
$("drop").onclick = () => {
  boxing = false;
  corner = box = null;
  dirty = true;
  cueSize();
  draw();
};
$("axis").onchange = refs;
for (let a of ["meaning", "cue", "level", "posePeer", "target"])
  $(a).oninput = () => (planDirty = true);
for (let a of ["fit", "readout", "verdict", "exception"])
  $(a).oninput = () => (dirty = true);
function clean() {
  if (dirty || planDirty) throw Error("Save the current changes first.");
}
$("more").onclick = guard(async () => {
  clean();
  let r = prompt("New reaction name without the prefix, e.g. ship-it")?.trim();
  if (!r) return;
  if (p.roster.includes(r)) {
    show(r);
    return;
  }
  await api("intent", {
    reaction: r,
    plan: { meaning: "", cue: "", level: 0, peer: "" },
  });
  show(r);
});
$("intent").onclick = guard(async () => {
  if (dirty)
    throw Error("Use Save & audit below to save both the plan and the review.");
  await api("intent", { reaction: n, plan: spec() });
  show(n, key);
  say("Plan saved.");
});
$("alt").onclick = guard(async () => {
  clean();
  let label = prompt(
    "Only after approval. What expression does this reference cover?",
  );
  if (label) {
    await api("alternate", { label });
    show(n, key);
  }
});
$("attach").onclick = guard(async () => {
  clean();
  await api("photo", {
    role: $("role").value,
    kind: $("kind").value,
    angle: $("angle").value,
    photo: await data($("extraPhoto").files[0]),
  });
  show(n, key);
});
$("handoff").onclick = guard(async () => {
  clean();
  let r = await fetch(path("handoff/" + n));
  if (!r.ok) throw Error("Reload the project first.");
  $("summary").value = await r.text();
  $("summary").hidden = false;
  $("summary").select();
});
$("compare").onclick = () => {
  let d = $("duel");
  d.hidden = !d.hidden;
  d.replaceChildren();
  if (d.hidden) return;
  for (let k of new Set(
    [p.selections[n], key, ...list(n).reverse()].filter(Boolean),
  )) {
    let card = el("div", "");
    card.append(
      el(
        "b",
        "v" +
          p.items[k].version +
          (k === p.selections[n] ? " · selected" : "") +
          (k === key ? " · viewing" : ""),
      ),
      image(path("proof/" + k)),
    );
    for (let tone of ["strip", "strip dark"]) {
      let strip = el("div", "");
      strip.className = tone;
      for (let z of [32, 24, 20, 16])
        strip.append(image(path("proof/" + k), z));
      card.append(strip);
    }
    let b = el("button", "Review v" + p.items[k].version);
    b.onclick = () => {
      if (ready()) show(n, k);
    };
    card.append(b);
    d.append(card);
  }
};
