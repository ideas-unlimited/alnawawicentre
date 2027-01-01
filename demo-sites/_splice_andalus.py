#!/usr/bin/env python3
"""One-off: replace the demo5 Gilded Grid theme with the Andalus arcade theme."""
import pathlib

p = pathlib.Path(__file__).parent / "build.py"
src = p.read_text(encoding="utf-8")

HERO_ANDALUS = '''HERO_ANDALUS = """
<header class="hero hero--andalus" id="top">
  <div class="arcade" aria-hidden="false">
    <div class="arch"><img src="assets/img-college.jpg" alt=""></div>
    <div class="arch"><img src="assets/img-women.jpg" alt=""></div>
    <div class="arch arch--center"><img src="assets/img-masjid-render.jpg" alt="Masjid Imam Nawawi concept"></div>
    <div class="arch"><img src="assets/img-youth.jpg" alt=""></div>
    <div class="arch"><img src="assets/img-library.jpg" alt=""></div>
  </div>
  <div class="andalus-copy">
    <p class="eyebrow">Masjid Imam Nawawi · Chester Hill, Sydney</p>
    <h1>Walk into a <em>legacy</em></h1>
    <p class="lead">A state-of-the-art mosque, a Shari&rsquo;ah college, an institute for Islamic thought and a
       home for youth and women — every doorway opens onto the same vision: reviving leadership
       through tradition, headed by the Grand Mufti of Australia.</p>
    <div class="btns">
      <a class="btn btn--ink" href="#donate">Support the vision</a>
      <a class="btn btn--ghost-ink" href="#programs">Step inside ↓</a>
    </div>
  </div>
  <div class="ornament-rule" aria-hidden="true"><span></span><svg viewBox="0 0 40 40" width="26" height="26"><g fill="none" stroke="#c9a227" stroke-width="2"><rect x="10" y="10" width="20" height="20"/><rect x="10" y="10" width="20" height="20" transform="rotate(45 20 20)"/></g></svg><span></span></div>
</header>
"""

PILLARS = """'''

CSS_ANDALUS = '''CSS_ANDALUS = CSS_EMERALD + """
/* --- Andalus: arcade of arches, duotone photography, gold-led donate band --- */
body{background:#f4efe3}
.nav{background:rgba(244,239,227,.95);border-bottom:1px solid rgba(11,61,46,.14)}
.hero--andalus{background:none;padding:3.2rem 1.5rem 2rem;text-align:center}
.arcade{display:grid;grid-template-columns:repeat(5,1fr);gap:18px;align-items:end;max-width:1080px;margin:0 auto}
.arch{border-radius:999px 999px 10px 10px;overflow:hidden;aspect-ratio:2/2.7;position:relative;background:linear-gradient(165deg,#0b3d2e 0%,#1c5c44 55%,#c9a227 130%);box-shadow:0 24px 50px -28px rgba(11,61,46,.5)}
.arch::after{content:"";position:absolute;inset:0;border:1.5px solid rgba(201,162,39,.55);border-radius:inherit;pointer-events:none}
.arch img{width:100%;height:100%;object-fit:cover;mix-blend-mode:luminosity;opacity:.9;animation:andalusDrift 14s ease-in-out infinite alternate}
@keyframes andalusDrift{from{transform:scale(1)}to{transform:scale(1.08)}}
.arch--center{aspect-ratio:2/3.4;box-shadow:0 30px 60px -26px rgba(11,61,46,.6)}
.arch--center img{animation-duration:18s}
.andalus-copy{max-width:760px;margin:2.6rem auto 0}
.hero--andalus .eyebrow{color:var(--green2)}
.hero--andalus h1{font-family:'Iowan Old Style','Palatino Linotype',Palatino,Georgia,serif;font-size:clamp(2.6rem,5.4vw,4.1rem);line-height:1.06;color:var(--green);font-weight:600;margin:.6rem 0 1rem;letter-spacing:-.01em}
.hero--andalus h1 em{font-style:italic;color:#a5801a}
.hero--andalus .lead{color:#5c665f;margin:0 auto 1.8rem;max-width:600px}
.hero--andalus .btns{justify-content:center}
.btn--ink{background:var(--green);color:#fff}
.btn--ghost-ink{border:1.5px solid var(--ink);color:var(--ink)}
.ornament-rule{display:flex;align-items:center;justify-content:center;gap:14px;margin:3.2rem auto 0;max-width:420px}
.ornament-rule span{flex:1;height:1px;background:linear-gradient(90deg,transparent,rgba(201,162,39,.7));}
.ornament-rule span:last-child{background:linear-gradient(90deg,rgba(201,162,39,.55),transparent)}
.eyebrow{color:var(--green2)}
.section-head h2,.programs h2,.vision h2,.team h2{font-family:'Iowan Old Style','Palatino Linotype',Palatino,Georgia,serif;color:var(--green)}
.section-head h2{font-size:clamp(1.8rem,3.2vw,2.5rem)}
.pillars{padding:3rem 1.5rem 1rem;max-width:1120px;margin:0 auto}
.pillar{background:none;box-shadow:none;border:0;border-radius:0;text-align:center}
.pillar img{border-radius:999px 999px 8px 8px;aspect-ratio:2/2.4;height:auto;background:linear-gradient(165deg,#0b3d2e,#1c5c44 60%,#c9a227)}
.pillar img{mix-blend-mode:luminosity;opacity:.92;width:100%;object-fit:cover}
.pillar:hover{transform:translateY(-4px)}
.pillar:hover img{mix-blend-mode:normal;opacity:1}
.pillar img{transition:mix-blend-mode .4s ease, opacity .4s ease}
.pillar__tag{color:#a5801a}
.pillar h3{font-family:Georgia,serif;font-size:1.15rem;margin-top:.6rem}
.pillar p{font-size:.86rem}
.programs{background:var(--green);color:#fff;padding:4rem 1.5rem}
.programs .section-lead{color:rgba(255,255,255,.78)}
.programs .eyebrow{color:var(--gold)}
.program{background:rgba(255,255,255,.05);border:1px solid rgba(201,162,39,.35);border-radius:18px}
.program h3{color:var(--goldsoft);font-family:Georgia,serif}
.program li{color:rgba(255,255,255,.78);border-bottom:1px dashed rgba(201,162,39,.3)}
.program li b{color:#fff}
.program img{height:140px;mix-blend-mode:luminosity;opacity:.9}
.vision{background:#f4efe3}
.stage{background:#fff;border:1px solid rgba(11,61,46,.12);border-radius:16px}
.stage span{background:var(--green);color:var(--gold)}
.team{max-width:1000px}
.team__media img{border-color:rgba(201,162,39,.6)}
.quote{background:none;padding:2rem 1.5rem 3rem;position:relative}
.quote p{position:relative;z-index:1;color:var(--green);font-size:1.3rem}
.quote span{color:var(--muted)}
.quote::before{content:"\\FD3D\\FE8D";position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);font-size:9rem;color:rgba(201,162,39,.12);font-family:serif;pointer-events:none}
.donate{background:linear-gradient(135deg,#c9a227 0%,#e3c463 55%,#d9b53f 100%);color:#123527}
.donate .eyebrow{background:none;color:#7c6210;padding:0}
.donate h2{color:#123527;font-family:Georgia,serif}
.donate p{color:rgba(18,53,39,.8)}
.donate__bank{background:rgba(255,255,255,.55);border:1px solid rgba(18,53,39,.25);border-radius:18px}
.donate__bank h3{color:#123527}
.donate__bank p{color:#123527}
.donate__bank .btn{background:var(--green);color:var(--goldsoft);font-weight:700}
.footer{background:#0a2f24}
.footer__logo{filter:none}
@media(max-width:960px){
  .arcade{gap:10px}
  .arch{aspect-ratio:2/2.4}
  .arch--center{aspect-ratio:2/2.9}
}
@media(max-width:680px){
  .arcade{grid-template-columns:repeat(3,1fr)}
  .arch:nth-child(4),.arch:nth-child(5){display:none}
  .pillar-grid{grid-template-columns:repeat(2,1fr)}
}
@media(max-width:520px){.pillar-grid{grid-template-columns:1fr}.arcade{grid-template-columns:repeat(3,1fr)}}
"""

'''

# --- replace hero block ---
hero_start = src.index('HERO_GRID = """')
pillars_start = src.index('PILLARS = """')
src = src[:hero_start] + HERO_ANDALUS + src[pillars_start:]

# --- replace CSS_GRID with CSS_ANDALUS ---
css_start = src.index('CSS_GRID = CSS_EMERALD + """')
assembly_marker = "# ---------------------------------------------------------------------------\n# Assembly"
assembly_start = src.index(assembly_marker)
src = src[:css_start] + CSS_ANDALUS + src[assembly_start:]

# --- update THEMES demo5 entry ---
old_entry = '''    ("demo5-gilded-grid", "Gilded Grid", "grid", HERO_GRID, CSS_GRID, None, None, None,
     "Ivory bento mosaic: rounded tiles, big green hero tile with gold pattern, photo/stat/place tiles, gold numerals."),'''
new_entry = '''    ("demo5-andalus", "Andalus", "andalus", HERO_ANDALUS, CSS_ANDALUS, None, None, None,
     "Golden-hour arcade: five arch windows with emerald-gold duotone photos, huge serif headline, green programs band, gold donate band."),'''
assert old_entry in src, "demo5 THEMES entry not found"
src = src.replace(old_entry, new_entry, 1)

p.write_text(src, encoding="utf-8")
print("replaced gilded grid with andalus")
