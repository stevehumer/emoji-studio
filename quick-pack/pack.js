"use strict";
const $ = (id) => document.getElementById(id);
const items = [];
let busy = false;
const slug = (s) =>
  s
    .toLowerCase()
    .normalize("NFKD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "");
const full = (x) =>
  [slug($("prefix").value), slug(x.field.value)].filter(Boolean).join("-");
function validate() {
  const names = items.map(full);
  let valid = !$("prefix").value.trim() || !!slug($("prefix").value);
  $("prefix").setAttribute("aria-invalid", !valid);
  for (let [i, x] of items.entries()) {
    let name = names[i],
      bad =
        !slug(x.field.value) ||
        name.length > 80 ||
        names.indexOf(name) !== names.lastIndexOf(name);
    if (bad) valid = false;
    x.field.setAttribute("aria-invalid", bad);
    x.label.textContent = ":" + name + ":";
  }
  $("count").textContent =
    items.length + " reaction" + (items.length === 1 ? "" : "s");
  $("message").textContent = valid
    ? "128 × 128 transparent PNGs + one offline gallery"
    : "Use distinct names with letters or digits, up to 80 characters including the prefix.";
  $("try").disabled = busy || items.length > 0;
  $("save").disabled = busy || !items.length || !valid;
}
function tile(name, uri, bytes) {
  const card = document.createElement("article"),
    frame = document.createElement("i"),
    field = document.createElement("input"),
    label = document.createElement("code"),
    remove = document.createElement("button"),
    img = new Image();
  const item = { field, label, uri, bytes };
  img.alt = "Reaction preview";
  img.src = uri;
  frame.append(img);
  field.value = name;
  field.setAttribute("aria-label", "Reaction name");
  field.spellcheck = false;
  field.oninput = validate;
  remove.textContent = "×";
  remove.setAttribute("aria-label", "Remove image");
  remove.onclick = () => {
    items.splice(items.indexOf(item), 1);
    card.remove();
    validate();
  };
  card.append(remove, frame, field, label);
  $("grid").append(card);
  items.push(item);
}
async function read(file) {
  if (file.size > 25 * 1024 ** 2) throw Error("Limit each PNG to 25 MB.");
  let header = new DataView(await file.slice(0, 24).arrayBuffer());
  if (
    header.byteLength < 24 ||
    header.getUint32(0) !== 0x89504e47 ||
    header.getUint32(4) !== 0x0d0a1a0a
  )
    throw Error("Choose a PNG.");
  let w = header.getUint32(16),
    h = header.getUint32(20);
  if (w * h > 40000000 || !w || !h)
    throw Error("Use a valid PNG under 40 megapixels.");
  let bitmap = await createImageBitmap(file);
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 128;
  let ctx = canvas.getContext("2d", { willReadFrequently: true }),
    scale = Math.min(1, 126 / Math.max(w, h));
  ctx.imageSmoothingQuality = "high";
  if (w === 128 && h === 128) ctx.drawImage(bitmap, 0, 0);
  else
    ctx.drawImage(
      bitmap,
      (128 - w * scale) / 2,
      (128 - h * scale) / 2,
      w * scale,
      h * scale,
    );
  bitmap.close();
  const px = ctx.getImageData(0, 0, 128, 128).data;
  let visible = false,
    clear = false;
  for (let y = 1; y < 127; y++)
    for (let x = 1; x < 127; x++) {
      const a = px[4 * (128 * y + x) + 3];
      visible ||= a > 15;
      clear ||= !a;
    }
  if (!visible || !clear)
    throw Error("Use visible artwork with a transparent background.");
  // Re-encode the rendered canvas so source metadata never goes into the pack.
  const uri = canvas.toDataURL("image/png");
  const bytes = Uint8Array.from(atob(uri.split(",")[1]), (c) =>
    c.charCodeAt(0),
  );
  if (bytes.length > 131072) throw Error("This PNG exceeds 128 KiB.");
  tile(slug(file.name.replace(/\.png$/i, "")), uri, bytes);
}
async function add(files) {
  if (busy) return;
  busy = true;
  $("add").disabled = true;
  validate();
  const errors = [];
  try {
    for (let f of files) {
      if (items.length >= 100) {
        errors.push("The pack is full.");
        break;
      }
      try {
        await read(f);
      } catch (e) {
        errors.push(f.name + " — " + e.message);
      }
    }
  } finally {
    busy = false;
    $("add").disabled = false;
    $("notice").textContent = errors.join(" ");
    validate();
  }
}
const samples = JSON.parse($("samples").textContent);
$("try").hidden = !Object.keys(samples).length;
$("try").onclick = async () => {
  if (busy || items.length) return;
  if (!$("prefix").value) $("prefix").value = "pip";
  await add(
    Object.entries(samples).map(
      ([name, payload]) =>
        new File(
          [Uint8Array.from(atob(payload), (c) => c.charCodeAt(0))],
          name + ".png",
          { type: "image/png" },
        ),
    ),
  );
};
$("add").onclick = () => $("files").click();
$("files").onchange = async (e) => {
  await add([...e.target.files]);
  e.target.value = "";
};
window.ondragover = (e) => {
  e.preventDefault();
  $("drop").classList.add("over");
};
window.ondragleave = () => $("drop").classList.remove("over");
window.ondrop = (e) => {
  e.preventDefault();
  $("drop").classList.remove("over");
  add([...e.dataTransfer.files]);
};
$("prefix").oninput = validate;
$("size").onchange = (e) =>
  document.body.style.setProperty("--size", e.target.value + "px");
for (let [k, cls, on, off] of [
  ["night", "dark", "Light tiles", "Dark tiles"],
  ["hide", "blind", "Show names", "Hide names"],
]) {
  $(k).onclick = (e) => {
    let active = $("grid").classList.toggle(cls);
    e.target.setAttribute("aria-pressed", active);
    e.target.textContent = active ? on : off;
  };
}
// Store already-compressed PNGs directly. Counts and lengths are bounded by the UI.
// ZIP uses little-endian fields and a CRC-32 for each member.
function zip(entries) {
  let parts = [],
    directory = [],
    offset = 0;
  const encode = (s) => new TextEncoder().encode(s);
  const u16 = (n) => new Uint8Array([n, n >>> 8]),
    u32 = (n) => new Uint8Array([n, n >>> 8, n >>> 16, n >>> 24]);
  for (let [path, b] of entries) {
    let name = encode(path),
      crc = -1;
    for (let c of b) {
      crc ^= c;
      for (let i = 0; i < 8; i++)
        crc = (crc >>> 1) ^ (crc & 1 ? 0xedb88320 : 0);
    }
    let common = [
      u16(20),
      u16(0),
      u16(0),
      u16(0),
      u16(33),
      u32(~crc),
      u32(b.length),
      u32(b.length),
      u16(name.length),
      u16(0),
    ];
    parts.push(u32(0x04034b50), ...common, name, b);
    directory.push(
      u32(0x02014b50),
      u16(20),
      ...common,
      u16(0),
      u16(0),
      u16(0),
      u32(0),
      u32(offset),
      name,
    );
    offset += 30 + name.length + b.length;
  }
  let size = directory.reduce((s, x) => s + x.length, 0);
  return new Blob(
    [
      ...parts,
      ...directory,
      u32(0x06054b50),
      u16(0),
      u16(0),
      u16(entries.length),
      u16(entries.length),
      u32(size),
      u32(offset),
      u16(0),
    ],
    { type: "application/zip" },
  );
}
$("save").onclick = () => {
  validate();
  if ($("save").disabled) return;
  // Only sanitized ASCII slugs and canvas-produced data URLs enter the gallery.
  const cards = items
    .map(
      (x) =>
        '<figure><img width="128" height="128" alt="' +
        full(x) +
        '" src="' +
        x.uri +
        '"><figcaption>:' +
        full(x) +
        ":</figcaption></figure>",
    )
    .join("");
  let gallery =
    '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Emoji Studio</title><style>body{font:16px system-ui;margin:6%;color:#174237}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:16px}figure{margin:0;padding:18px;border-radius:14px;background:#eef3ef;text-align:center;overflow-wrap:anywhere}</style><h1>Emoji Studio</h1><p>Use the PNGs alongside this page to add your emoji.</p><main>' +
    cards +
    "</main>";
  let archive = zip([
    ...items.map((x) => [full(x) + ".png", x.bytes]),
    ["Index.html", new TextEncoder().encode(gallery)],
  ]);
  let a = document.createElement("a");
  a.href = URL.createObjectURL(archive);
  a.download = (slug($("prefix").value) || "emoji") + "-pack.zip";
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 30000);
};
