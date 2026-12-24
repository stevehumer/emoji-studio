"""Offline single-reaction ballot. No photos or private review data embedded."""

from base64 import b64encode
from html import escape

from .review import digest


def ballot(p, args, file):
    name = args.reaction
    versions = {i["version"]: k for k, i in p["items"].items() if i["name"] == name}
    chosen = list(args.versions)
    if not (
        2 <= len(chosen) <= 5
        and len(set(chosen)) == len(chosen)
        and set(chosen) <= set(versions)
        and args.pick in chosen
    ):
        raise ValueError(
            "Use two to five distinct versions and a pick from this reaction."
        )
    title = escape(p["name"] + "-" + name)
    cards = []
    for letter, ver in zip("ABCDE", chosen):
        k = versions[ver]
        b = file(p, k, "proof").read_bytes()
        if digest(b) != k:
            raise ValueError("Changed proof")
        uri = "data:image/png;base64," + b64encode(b).decode()
        badge = " · current" if p["selections"].get(name) == k else ""
        hint = "<em>My pick</em>" if args.pick == ver else ""
        small = "".join(
            f'<img width="{z}" src="{uri}" alt="">' for z in (32, 24, 20, 16)
        )
        cards.append(
            f'<article><h2>{letter} · v{ver}{badge}</h2><img width="128" alt="{letter}" src="{uri}"><div>{small}</div><div class="night">{small}</div><button data-v="{letter} (v{ver})">Pick {letter}</button>{hint}</article>'
        )
    page = """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1">
<style>body{font:16px system-ui;margin:4vh auto;padding:12px;max-width:1060px;color:#193637;background:#f4f5f1}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(230px,100%),1fr));gap:12px}article{background:white;padding:10px;border-radius:14px;text-align:center}article div{display:flex;align-items:center;justify-content:space-evenly;padding:9px;border-radius:10px}.night{background:#21232b}h2{font-size:18px}button,textarea{font:inherit;padding:10px;border-radius:9px;border:1px solid #869b98;margin:10px 0;background:white}button{cursor:pointer}button[aria-pressed=true],#copy{background:#075953;color:white}em{margin:8px;color:#096852}textarea{display:block;width:95%}.blind em,.blind p{display:none}</style>"""
    page += (
        f'<title>{title} · Vote</title><h1>{title}</h1><button id="hint">Hide recommendation</button><main>'
        + "".join(cards)
        + "</main><p>"
        + escape(args.why)
        + "</p>"
    )
    page += """<button data-v="Open">Try again</button><textarea placeholder="Notes" aria-label="Notes"></textarea><button id="copy">Copy vote</button> <output></output><textarea hidden readonly aria-label="Copy manually" style="display:none"></textarea>
<script>
let selected='',all=document.querySelectorAll('[data-v]'),statusText=document.querySelector('output')
for(let b of all)b.onclick=()=>{selected=b.dataset.v;for(let a of all)a.setAttribute('aria-pressed',a===b);statusText.value=selected}
document.querySelector('#hint').onclick=e=>e.target.textContent=document.body.classList.toggle('blind')?'Show recommendation':'Hide recommendation'
document.querySelector('#copy').onclick=async()=>{
 if(!selected){statusText.value='Choose a version first';return}
 const [notes,manual]=document.querySelectorAll('textarea'),text=document.querySelector('h1').textContent+' = '+selected+' — '+notes.value
 try{await navigator.clipboard.writeText(text);statusText.value='Copied'}catch{manual.hidden=false;manual.style.display='block';manual.value=text;manual.select();statusText.value='Copy the selected text'}
}
</script>"""
    with args.out.open("x", encoding="utf8") as f:
        f.write(page)
