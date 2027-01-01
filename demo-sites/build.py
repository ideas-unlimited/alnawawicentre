#!/usr/bin/env python3
"""Build the five static demo sites for the Al Nawawi Centre rebrand.

Each demo is a self-contained single-page site (index.html + assets/) that
mirrors the real content of alnawawicentre.org.au. Generated into ./out/<name>/
so they can be rsynced to the VPS as demo1..demo5.*.sslip.io doc roots.

Usage: python build.py
"""
import shutil
import pathlib
from html import escape

ROOT = pathlib.Path(__file__).parent
ASSETS = ROOT / "assets"
OUT = ROOT / "out"

# ---------------------------------------------------------------------------
# Real content (scraped from https://alnawawicentre.org.au/)
# ---------------------------------------------------------------------------

NAV = """
<nav class="nav">
  <a class="brand" href="#top"><img src="assets/logo-white.png" alt="Al Nawawi Centre" class="brand__logo"><span>Al&nbsp;Nawawi Centre</span></a>
  <button class="nav__toggle" aria-label="Open menu" onclick="document.querySelector('.nav__links').classList.toggle('open')">&#9776;</button>
  <div class="nav__links">
    <a href="#pillars">Our Centre</a>
    <a href="#programs">Programs</a>
    <a href="#vision">The Vision</a>
    <a href="#team">Our Team</a>
    <a href="#contact">Contact</a>
    <a class="nav__cta" href="#donate">Donate</a>
  </div>
</nav>
"""

HERO_EMERALD = """
<header class="hero hero--emerald" id="top">
  <p class="eyebrow">Masjid Imam Nawawi · Chester Hill, Sydney</p>
  <h1>A new home for Islam in Australia — reviving leadership through tradition</h1>
  <p class="lead">A state-of-the-art mosque, a pioneering Shari&rsquo;ah college, a research institute and
     facilities for youth and women — serving the whole community. Headed by the Grand Mufti of Australia,
     Professor Dr Ibrahim Abu Muhammad.</p>
  <div class="btns">
    <a class="btn btn--gold" href="#donate">Support the vision</a>
    <a class="btn btn--ghost" href="#programs">Explore our programs</a>
  </div>
</header>
"""

HERO_GRAND = """
<header class="hero hero--grand" id="top">
  <p class="eyebrow">Masjid Imam Nawawi · An Unprecedented Vision</p>
  <h1>Reviving leadership through <em>tradition</em> — a new home for Islam in Australia</h1>
  <div class="arch"><img src="assets/img-masjid-render.jpg" alt="Masjid Imam Nawawi concept"></div>
  <p class="lead">Headed by the Grand Mufti of Australia, Professor Dr Ibrahim Abu Muhammad, the Centre will
     offer rays of hope, renewal and unity for the Muslims of Sydney and Australia.</p>
  <div class="btns">
    <a class="btn btn--gold" href="#donate">Support the vision</a>
    <a class="btn btn--ghost" href="#programs">Explore the project</a>
  </div>
</header>
"""

HERO_MODERN = """
<header class="hero hero--modern" id="top">
  <div class="hero__text">
    <p class="eyebrow">An unprecedented vision · Sydney, Australia</p>
    <h1>A new home for Islam in Australia — <em>reviving leadership through tradition</em></h1>
    <p class="lead">Masjid Imam Nawawi will be a state-of-the-art mosque and community mega-centre:
       worship, learning, youth, women&rsquo;s facilities and mental-health services under one roof.</p>
    <div class="btns">
      <a class="btn btn--solid" href="#donate">Donate now</a>
      <a class="btn btn--line" href="#programs">Our programs</a>
    </div>
  </div>
  <div class="hero__media">
    <img src="assets/img-masjid-render.jpg" alt="Masjid Imam Nawawi concept">
    <span class="chip">Masjid Imam Nawawi — 10 Gurney Rd, Chester Hill</span>
  </div>
</header>
"""

HERO_ORNAMENT = """
<header class="hero hero--ornament" id="top">
  <div class="hero__grid">
    <div class="hero__text">
      <p class="eyebrow">Welcome to Al Nawawi Centre</p>
      <h1>Serving faith, knowledge and community in Sydney&rsquo;s west</h1>
      <p class="lead">Join us for daily prayers, Qur&rsquo;an college, adult lessons and junior halaqat —
         and help us build Masjid Imam Nawawi, a landmark centre for generations to come.</p>
      <div class="btns">
        <a class="btn btn--gold" href="#donate">Donate</a>
        <a class="btn btn--outline" href="#programs">Programs &amp; classes</a>
      </div>
    </div>
    <div class="hero__media arch-lg">
      <img src="assets/hero-mosque.jpg" alt="Mosque interior">
    </div>
  </div>
  <div class="prayer-strip">
    <div><span>Fajr</span><b>05:10</b></div>
    <div><span>Dhuhr</span><b>13:00</b></div>
    <div><span>Asr</span><b>15:30</b></div>
    <div><span>Maghrib</span><b>17:45</b></div>
    <div><span>Isha</span><b>19:15</b></div>
    <div class="is-jumuah"><span>Jumu&rsquo;ah</span><b>13:30</b></div>
  </div>
</header>
"""

HERO_EDITORIAL = """
<header class="hero hero--editorial" id="top">
  <p class="eyebrow">Al Nawawi Centre — Chester Hill, NSW</p>
  <h1>Faith, knowledge &amp; community —<br>a legacy for generations</h1>
  <figure class="hero__figure"><img src="assets/img-community.jpg" alt="The community at prayer"></figure>
  <p class="lead">Al Nawawi Centre is building Masjid Imam Nawawi — a state-of-the-art mosque and community
     hub in Chester Hill — while running weekly programs today: lessons, Qur&rsquo;an college and junior halaqat.</p>
  <div class="btns">
    <a class="btn btn--ink" href="#donate">Support the vision</a>
    <a class="btn btn--ghost-ink" href="#programs">See weekly programs</a>
  </div>
</header>
"""

PILLARS = """
<section class="pillars" id="pillars">
  <div class="section-head">
    <p class="eyebrow">Our Centre</p>
    <h2>Four pillars of the vision</h2>
    <p class="section-lead">Al Nawawi Centre will be a game-changing milestone for the Australian Muslim
       community for decades to come.</p>
  </div>
  <div class="pillar-grid">
    <a class="pillar" href="#vision">
      <img src="assets/img-college.jpg" alt="Students studying Islamic sciences" loading="lazy">
      <span class="pillar__tag">Education</span>
      <h3>Imam Nawawi Shari&rsquo;ah College</h3>
      <p>Quality Islamic education for every level of the community — from children and youth to mature
         adults — taught by qualified teachers shaped in the Australian context.</p>
    </a>
    <a class="pillar" href="#vision">
      <img src="assets/img-library.jpg" alt="Research library" loading="lazy">
      <span class="pillar__tag">Research</span>
      <h3>Nawawi Institute for Islamic Thought</h3>
      <p>A think tank of scholars and researchers pioneering thought leadership and renewal (tajdeed),
         answering the critical questions facing Australia&rsquo;s Muslims.</p>
    </a>
    <a class="pillar" href="#vision">
      <img src="assets/img-youth.jpg" alt="Young people together" loading="lazy">
      <span class="pillar__tag">Youth</span>
      <h3>Empowering Youth</h3>
      <p>A dynamic youth hub: tailored programs, culturally sensitive mental-health services and quality
         sporting facilities for the next generation of leaders.</p>
    </a>
    <a class="pillar" href="#vision">
      <img src="assets/img-women.jpg" alt="Women's facilities" loading="lazy">
      <span class="pillar__tag">Women</span>
      <h3>Women &amp; Al Nawawi Centre</h3>
      <p>Purpose-built prayer spaces, women-exclusive classes and seminars, and women&rsquo;s leadership at
         the heart of community planning.</p>
    </a>
  </div>
</section>
"""

PROGRAMS = """
<section class="programs" id="programs">
  <div class="section-head">
    <p class="eyebrow">2026 Programs</p>
    <h2>Weekly programs for every age</h2>
    <p class="section-lead">Lessons in English and Arabic, Qur&rsquo;an college for all levels, and halaqat
       for kids and teens — everyone is welcome.</p>
  </div>
  <div class="program-grid">
    <article class="program">
      <img src="assets/img-wudu.jpg" alt="Adult lessons" loading="lazy">
      <div class="program__body">
        <h3>Adult Lessons</h3>
        <ul>
          <li><b>Afterlife Series</b> — open to all; Saturdays after Maghrib</li>
          <li><b>Mercy to the Worlds</b> — life of the Prophet ﷺ; Saturdays after Isha</li>
          <li><b>Path of Light</b> — sisters&rsquo; Arabic lesson; Saturdays 2–4pm</li>
          <li><b>Deen Unlocked</b> — your easy path to Islamic studies; Sundays 10:30am</li>
          <li><b>Sisters Halaqa</b> — tafsir, spirituality &amp; social issues; fortnightly Saturdays</li>
        </ul>
      </div>
    </article>
    <article class="program">
      <img src="assets/hero-rugs.jpg" alt="Qur'an college" loading="lazy">
      <div class="program__body">
        <h3>Qur&rsquo;an College</h3>
        <ul>
          <li><b>Kids — all levels</b> — segregated classes; focus on fluency, memorisation &amp; tajweed</li>
          <li><b>Adults — all levels</b> — start reading with understanding and clarity</li>
          <li>Improve recitation &amp; tajweed for those who can already read</li>
          <li>Available for both male &amp; female students</li>
        </ul>
      </div>
    </article>
    <article class="program">
      <img src="assets/img-youth.jpg" alt="Junior program" loading="lazy">
      <div class="program__body">
        <h3>Junior Program</h3>
        <ul>
          <li><b>Girls Halaqa for Teens</b> — talks, sports &amp; activities, fortnightly</li>
          <li><b>Boys Halaqa for Teens</b> — fortnightly WhatsApp halaqa group</li>
          <li><b>Circle of Light</b> — Allah&rsquo;s Names &amp; Attributes + fitness; fortnightly Saturdays</li>
        </ul>
      </div>
    </article>
  </div>
</section>
"""

VISION = """
<section class="vision" id="vision">
  <div class="section-head">
    <p class="eyebrow">The Path</p>
    <h2>Towards a grand vision</h2>
    <p class="section-lead">How we achieve this lofty goal — four stages from funding to a finished home
       for our community.</p>
  </div>
  <div class="stage-grid">
    <div class="stage"><span>1</span><h3>Project funding &amp; land</h3><p>Initial project funding and settlement of the land at Gurney Rd.</p></div>
    <div class="stage"><span>2</span><h3>Interim facilities</h3><p>Preliminary construction of interim facilities so programs can begin on site.</p></div>
    <div class="stage"><span>3</span><h3>Approvals &amp; architecture</h3><p>Development approvals, architecture and planning for the full centre.</p></div>
    <div class="stage"><span>4</span><h3>Construction</h3><p>Construction of the new Masjid Imam Nawawi building — a home for generations.</p></div>
  </div>
</section>
"""

TEAM = """
<section class="team" id="team">
  <div class="team__grid">
    <div class="team__media"><img src="assets/team-mufti.png" alt="Dr Ibrahim Abu Muhammad"></div>
    <div class="team__text">
      <p class="eyebrow">Our Team</p>
      <h2>Led by the Grand Mufti of Australia</h2>
      <p>Al Nawawi Centre is led by <b>Dr Ibrahim Abu Muhammad</b>, the Grand Mufti of Australia and the
         genesis of this vision — supported by an active committee of community leaders.</p>
      <p>Dr Ibrahim studied at Al Azhar University, is the author of over 25 Islamic books, and has led
         community projects including Qur&rsquo;an al-Kareem radio and a respite centre for people with
         special needs.</p>
      <div class="team__names">
        <span>Talal Elcheikh · Senior Strategic Advisor</span>
        <span>Mohsen Abdelraheem · Director</span>
        <span>Samir Bennegadi · Media Advisor</span>
        <span>Mahmoud Nahya · Project Support</span>
        <span>Ahmed Bashir Hijazi · Public Relations</span>
        <span>Mona Abdelraheem · Women&rsquo;s &amp; Youth Affairs</span>
      </div>
    </div>
  </div>
</section>
"""

QUOTE = """
<section class="quote">
  <p>&ldquo;Whoever builds a masjid in which the Name of Allah is mentioned, Allah will build a house
     for him in Paradise.&rdquo;</p>
  <span>— Sunan Ibn Majah</span>
</section>
"""

DONATE = """
<section class="donate" id="donate">
  <div class="donate__inner">
    <div>
      <p class="eyebrow">Support the vision</p>
      <h2>Your support is needed urgently</h2>
      <p>Help give support to Islam in Australia through our centre. All donations go directly to
         establishing Al Nawawi Centre.</p>
    </div>
    <div class="donate__bank">
      <h3>Direct bank transfer</h3>
      <p><b>Name:</b> Salsabeel Care Limited</p>
      <p><b>BSB:</b> 082-356 &nbsp; <b>Acc:</b> 337 889 781</p>
      <p><b>Reference:</b> Al Nawawi Centre</p>
      <a class="btn" href="mailto:info@alnawawicentre.org.au">Email us about donating</a>
    </div>
  </div>
</section>
"""

FOOTER = """
<footer class="footer" id="contact">
  <div class="footer__cols">
    <div>
      <img class="footer__logo" src="assets/logo-white.png" alt="Al Nawawi Centre logo">
      <p>An unprecedented vision to support the growth of Islam in Australia —
         Masjid Imam Nawawi, a state-of-the-art mosque and community hub.</p>
    </div>
    <div>
      <h4>Explore</h4>
      <a href="#pillars">Our Centre</a>
      <a href="#programs">Programs</a>
      <a href="#vision">The Vision</a>
      <a href="#team">Our Team</a>
      <a href="#donate">Donate</a>
    </div>
    <div>
      <h4>Visit &amp; contact</h4>
      <p>10 Gurney Rd, Chester Hill<br>NSW 2162, Australia</p>
      <p><a href="mailto:info@alnawawicentre.org.au">info@alnawawicentre.org.au</a></p>
    </div>
  </div>
  <div class="footer__bottom">
    <span>© Al Nawawi Centre. All rights reserved.</span>
    <span>Faith · Knowledge · Community</span>
  </div>
</footer>
"""

# ---------------------------------------------------------------------------
# Theme CSS — one file per demo
# ---------------------------------------------------------------------------

CSS_EMERALD = """
:root{--green:#0b3d2e;--green2:#115e47;--gold:#c9a227;--goldsoft:#f0e2b6;--cream:#faf6ee;--sand:#efe7d6;--ink:#1c2b27;--muted:#56645f;--star:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='64' height='64' viewBox='0 0 64 64'%3E%3Cg fill='none' stroke='%23c9a227' stroke-opacity='0.16' stroke-width='1.2'%3E%3Crect x='16' y='16' width='32' height='32'/%3E%3Crect x='16' y='16' width='32' height='32' transform='rotate(45 32 32)'/%3E%3Ccircle cx='32' cy='32' r='5'/%3E%3C/g%3E%3C/svg%3E")}
*{margin:0;padding:0;box-sizing:border-box}
html{scroll-behavior:smooth}
body{font-family:system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;background:var(--cream);color:var(--ink);line-height:1.65}
h1,h2,h3{font-family:'Iowan Old Style','Palatino Linotype',Palatino,Georgia,serif}
img{max-width:100%;display:block}
a{color:inherit;text-decoration:none}
.nav{position:sticky;top:0;z-index:50;display:flex;align-items:center;justify-content:space-between;padding:.9rem 1.5rem;background:rgba(250,246,238,.95);border-bottom:1px solid rgba(11,61,46,.12);backdrop-filter:blur(8px)}
.brand{display:flex;align-items:center;gap:.6rem;font-family:Georgia,serif;font-weight:700;color:var(--green);font-size:1.05rem}
.brand__logo{height:34px;width:auto}
.nav__links{display:flex;gap:1.4rem;align-items:center;font-size:.9rem}
.nav__links a:hover{color:var(--green2)}
.nav__cta{background:var(--gold);color:var(--green)!important;padding:.5rem 1.1rem;border-radius:999px;font-weight:700}
.nav__toggle{display:none;background:none;border:0;font-size:1.5rem;cursor:pointer;color:var(--green)}
.hero{background-color:var(--green);background-image:var(--star);text-align:center;padding:5rem 1.5rem 6.5rem;color:#fff}
.eyebrow{color:var(--gold);letter-spacing:.18em;text-transform:uppercase;font-size:.74rem;font-weight:600;margin-bottom:1rem}
.hero h1{font-size:clamp(1.9rem,4.2vw,3rem);line-height:1.2;max-width:760px;margin:0 auto 1.1rem;font-weight:600}
.hero .lead{color:rgba(255,255,255,.88);max-width:620px;margin:0 auto 1.8rem;font-size:1rem}
.btns{display:flex;gap:.8rem;justify-content:center;flex-wrap:wrap}
.btn{display:inline-block;padding:.8rem 1.6rem;border-radius:999px;font-weight:600;font-size:.92rem;transition:transform .15s ease, box-shadow .15s ease}
.btn:hover{transform:translateY(-1px)}
.btn--gold{background:var(--gold);color:var(--green)}
.btn--ghost{border:1.5px solid rgba(255,255,255,.55);color:#fff}
.btn--outline{border:1.5px solid var(--green);color:var(--green)}
.btn--ink{background:var(--green);color:#fff}
.btn--ghost-ink{border:1.5px solid var(--ink);color:var(--ink)}
.pillars{padding:4.5rem 1.5rem 1rem;max-width:1150px;margin:0 auto}
.section-head{text-align:center;max-width:640px;margin:0 auto 2.4rem}
.section-head h2,.programs h2,.vision h2{font-size:clamp(1.5rem,3vw,2.1rem);color:var(--green);margin-bottom:.6rem}
.section-lead{color:var(--muted)}
.pillar-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:1.1rem}
.pillar{background:#fff;border-radius:16px;overflow:hidden;box-shadow:0 18px 40px -24px rgba(11,61,46,.35);display:flex;flex-direction:column;transition:transform .18s ease}
.pillar:hover{transform:translateY(-4px)}
.pillar img{height:150px;width:100%;object-fit:cover}
.pillar__tag{margin:1rem 1.1rem .2rem;color:var(--gold);font-weight:700;font-size:.72rem;letter-spacing:.12em;text-transform:uppercase}
.pillar h3{color:var(--green);font-size:1.06rem;margin:0 1.1rem .4rem}
.pillar p{color:var(--muted);font-size:.85rem;padding:0 1.1rem 1.2rem}
.programs{padding:4rem 1.5rem;max-width:1150px;margin:0 auto}
.program-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:1.1rem}
.program{background:#fff;border-radius:16px;overflow:hidden;border:1px solid rgba(11,61,46,.1);display:flex;flex-direction:column}
.program img{height:160px;width:100%;object-fit:cover}
.program__body{padding:1.2rem}
.program h3{color:var(--green);margin-bottom:.6rem}
.program ul{list-style:none}
.program li{font-size:.86rem;color:var(--muted);padding:.3rem 0;border-bottom:1px dashed rgba(11,61,46,.12)}
.program li:last-child{border-bottom:0}
.program li b{color:var(--ink)}
.vision{background:var(--sand);padding:4rem 1.5rem;text-align:center}
.stage-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:1rem;max-width:1100px;margin:0 auto;text-align:left}
.stage{background:#fff;border-radius:14px;padding:1.3rem}
.stage span{display:inline-grid;place-items:center;width:2.2rem;height:2.2rem;border-radius:50%;background:var(--green);color:var(--gold);font-weight:700;margin-bottom:.7rem}
.stage h3{color:var(--green);font-size:1rem;margin-bottom:.3rem}
.stage p{color:var(--muted);font-size:.84rem}
.team{padding:4.5rem 1.5rem;max-width:1050px;margin:0 auto}
.team__grid{display:grid;grid-template-columns:320px 1fr;gap:2.5rem;align-items:center}
.team__media img{border-radius:50%;border:5px solid var(--goldsoft);width:280px;margin:0 auto}
.team h2{color:var(--green);margin-bottom:.8rem;font-size:clamp(1.4rem,2.6vw,1.9rem)}
.team p{color:var(--muted);margin-bottom:.7rem;font-size:.95rem}
.team__names{display:flex;flex-wrap:wrap;gap:.5rem;margin-top:1rem}
.team__names span{background:#fff;border:1px solid rgba(11,61,46,.15);border-radius:999px;padding:.35rem .85rem;font-size:.78rem;color:var(--green)}
.quote{background:var(--goldsoft);text-align:center;padding:2.6rem 1.5rem}
.quote p{font-family:Georgia,serif;color:var(--green);font-size:1.25rem;max-width:640px;margin:0 auto .4rem}
.quote span{color:var(--muted);font-size:.84rem}
.donate{background:var(--green);color:#fff;padding:4rem 1.5rem}
.donate__inner{max-width:1000px;margin:0 auto;display:grid;grid-template-columns:1.1fr .9fr;gap:2.5rem;align-items:center}
.donate h2{font-size:clamp(1.4rem,2.6vw,1.9rem);margin-bottom:.7rem}
.donate p{color:rgba(255,255,255,.85)}
.donate__bank{background:rgba(255,255,255,.07);border:1px solid rgba(201,162,39,.4);border-radius:16px;padding:1.6rem}
.donate__bank h3{color:var(--goldsoft);margin-bottom:.8rem}
.donate__bank p{margin-bottom:.35rem;font-size:.92rem}
.donate__bank .btn{margin-top:1rem;background:var(--gold);color:var(--green);font-weight:700}
.footer{background:#082e23;color:#cfd8d3;padding:3.5rem 1.5rem 1.5rem}
.footer__cols{max-width:1050px;margin:0 auto;display:grid;grid-template-columns:1.2fr .8fr .9fr;gap:2rem}
.footer__logo{height:44px;width:auto;margin-bottom:1rem;filter:brightness(0) invert(1)}
.footer h4{color:#fff;margin-bottom:.8rem;font-family:Georgia,serif}
.footer a{display:block;padding:.22rem 0;font-size:.9rem}
.footer a:hover{color:var(--gold)}
.footer p{font-size:.9rem}
.footer__bottom{max-width:1050px;margin:2.5rem auto 0;padding-top:1.2rem;border-top:1px solid rgba(255,255,255,.12);display:flex;justify-content:space-between;flex-wrap:wrap;gap:.5rem;font-size:.8rem;color:#8ba198}
@media(max-width:960px){.pillar-grid{grid-template-columns:repeat(2,1fr)}.program-grid{grid-template-columns:1fr}.stage-grid{grid-template-columns:repeat(2,1fr)}.donate__inner{grid-template-columns:1fr}.team__grid{grid-template-columns:1fr;text-align:center}.footer__cols{grid-template-columns:1fr 1fr}}
@media(max-width:680px){.nav__toggle{display:block}.nav__links{display:none;position:absolute;top:100%;left:0;right:0;background:#fff;flex-direction:column;align-items:flex-start;padding:1rem 1.5rem;border-bottom:1px solid rgba(11,61,46,.12);gap:.8rem}.nav__links.open{display:flex}.pillar-grid,.stage-grid{grid-template-columns:1fr}}
"""

CSS_GRAND = CSS_EMERALD.replace(
    ':root{--green:#0b3d2e;--green2:#115e47;--gold:#c9a227;--goldsoft:#f0e2b6;--cream:#faf6ee;--sand:#efe7d6;--ink:#1c2b27;--muted:#56645f;--star:url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' width=\'64\' height=\'64\' viewBox=\'0 0 64 64\'%3E%3Cg fill=\'none\' stroke=\'%23c9a227\' stroke-opacity=\'0.16\' stroke-width=\'1.2\'%3E%3Crect x=\'16\' y=\'16\' width=\'32\' height=\'32\'/%3E%3Crect x=\'16\' y=\'16\' width=\'32\' height=\'32\' transform=\'rotate(45 32 32)\'/%3E%3Ccircle cx=\'32\' cy=\'32\' r=\'5\'/%3E%3C/g%3E%3C/svg%3E")}',
    ':root{--green:#07271d;--green2:#0f4a37;--gold:#c9a227;--goldsoft:#f0e2b6;--cream:#07271d;--sand:#0a3327;--ink:#eef2ef;--muted:#a7b8b0;--star:url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' width=\'96\' height=\'96\' viewBox=\'0 0 96 96\'%3E%3Cg fill=\'none\' stroke=\'%23c9a227\' stroke-opacity=\'0.10\' stroke-width=\'1\'%3E%3Cpath d=\'M48 6 L58 38 L90 48 L58 58 L48 90 L38 58 L6 48 L38 38 Z\'/%3E%3C/g%3E%3C/svg%3E")}'
) + """
/* --- Grand Green overrides --- */
body{background:var(--green);color:var(--ink)}
.nav{background:rgba(7,39,29,.9);border-bottom:1px solid rgba(201,162,39,.3)}
.nav__links a:hover{color:var(--gold)}
.nav__cta{background:var(--gold);color:#07271d!important;font-weight:800}
.hero{padding-bottom:3.5rem}
.hero h1{font-weight:500}
.hero h1 em{color:var(--gold);font-style:italic}
.arch{width:230px;height:300px;margin:1.5rem auto 1.6rem;border-radius:120px 120px 14px 14px;border:1.5px solid rgba(201,162,39,.55);overflow:hidden}
.arch img{width:100%;height:100%;object-fit:cover}
.hero .lead{color:rgba(255,255,255,.78)}
.btn--ghost{border-color:rgba(201,162,39,.6);color:var(--goldsoft)}
.pillar,.program,.stage{background:rgba(255,255,255,.05);border:1px solid rgba(201,162,39,.28);box-shadow:none}
.pillar h3,.program h3,.stage h3,.section-head h2,.programs h2,.vision h2,.team h2,.donate h2{color:var(--goldsoft)}
.pillar p,.program li,.stage p,.team p,.section-lead{color:var(--muted)}
.program li b{color:var(--goldsoft)}
.program li{border-bottom:1px dashed rgba(201,162,39,.25)}
.pillar__tag{color:var(--gold)}
.team__names span{background:rgba(255,255,255,.06);border-color:rgba(201,162,39,.3);color:var(--goldsoft)}
.team__media img{border-color:rgba(201,162,39,.5)}
.quote{background:var(--gold);color:#07271d}
.quote p{color:#07271d}
.quote span{color:rgba(7,39,29,.7)}
.donate{background:#052016;border-top:1px solid rgba(201,162,39,.25)}
.donate__bank .btn{background:var(--gold);color:#07271d}
.footer{background:#041a12}
"""

CSS_MODERN = CSS_EMERALD.replace(
    "h1,h2,h3{font-family:'Iowan Old Style','Palatino Linotype',Palatino,Georgia,serif}",
    "h1,h2,h3{font-family:system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;letter-spacing:-.02em}"
) + """
/* --- Emerald Modern overrides (photo-led, UMA-like structure, green/gold) --- */
body{background:#fff}
.nav{background:rgba(255,255,255,.96);box-shadow:0 2px 16px rgba(0,0,0,.08)}
.nav__cta{background:var(--green);color:#fff!important;border-radius:9px}
.hero{display:grid;grid-template-columns:1.05fr .95fr;gap:3rem;align-items:center;text-align:left;max-width:1160px;margin:0 auto;padding:4.5rem 1.5rem 3.5rem;background:#fff;color:var(--ink);background-image:none}
.hero h1{color:#14201c;text-align:left;margin:0 0 1rem}
.hero h1 em{color:var(--green2);font-style:normal}
.hero .lead{color:#5a6660;text-align:left;margin:0 0 1.6rem}
.hero .btns{justify-content:flex-start}
.eyebrow{color:var(--green2)}
.btn--solid{background:var(--green);color:#fff;border-radius:9px}
.btn--line{border:2px solid var(--green);color:var(--green);border-radius:9px}
.hero__text .eyebrow{margin-bottom:.8rem}
.hero__media{position:relative}
.hero__media img{border-radius:22px;width:100%;height:380px;object-fit:cover}
.chip{position:absolute;bottom:16px;left:16px;background:rgba(255,255,255,.94);color:var(--green);padding:.6rem 1rem;border-radius:12px;font-size:.78rem;font-weight:700}
.pillars{padding-top:2rem}
.pillar img{height:170px}
.pillar{border:1px solid rgba(11,61,46,.1);box-shadow:none;background:var(--sand)}
.pillar__tag{color:var(--green2)}
.pillar:hover{transform:translateY(-4px)}
.program{border:0;background:var(--sand)}
.program li b{color:var(--green)}
.vision{background:#fff;border-top:1px solid rgba(11,61,46,.08);border-bottom:1px solid rgba(11,61,46,.08)}
.stage{background:var(--sand)}
.team__media img{border:0;border-radius:24px;width:100%;max-width:300px}
.team__names span{background:var(--sand);border-color:transparent}
.quote{display:none}
.donate{background:linear-gradient(135deg,var(--green) 0%,var(--green2) 100%)}
.donate__bank{background:rgba(255,255,255,.1);border-color:rgba(240,226,182,.5)}
.donate__bank .btn{border-radius:9px}
.footer{background:#0a2f24}
.footer__logo{filter:none}
@media(max-width:960px){.hero{grid-template-columns:1fr;text-align:left}}
"""

CSS_ORNAMENT = CSS_EMERALD + """
/* --- Ornamental (Shaha/Almanar-inspired): arch imagery + prayer strip --- */
body{background:#fff}
.nav{background:var(--green);color:#fff}
.nav .brand{color:#fff}
.nav__links a{color:rgba(255,255,255,.92)}
.nav__links a:hover{color:var(--goldsoft)}
.nav__cta{background:var(--gold);color:var(--green)!important;font-weight:800}
.nav__toggle{color:#fff}
.hero{background-color:var(--green);background-image:none;padding:3.5rem 1.5rem 0;text-align:left;color:#fff;position:relative}
.hero__grid{display:grid;grid-template-columns:1.05fr .95fr;gap:2.5rem;align-items:center;max-width:1120px;margin:0 auto}
.hero h1{font-size:clamp(1.8rem,3.6vw,2.6rem);margin:0 0 1rem}
.hero .lead{margin:0 0 1.6rem;color:rgba(255,255,255,.85)}
.hero .btns{justify-content:flex-start}
.hero__media{height:340px;border-radius:170px 170px 16px 16px;overflow:hidden;border:3px solid rgba(201,162,39,.5)}
.hero__media img{width:100%;height:100%;object-fit:cover}
.prayer-strip{max-width:1120px;margin:2.2rem auto 0;display:grid;grid-template-columns:repeat(6,1fr);gap:.6rem;padding:0 0 2.4rem}
.prayer-strip div{background:rgba(255,255,255,.08);border:1px solid rgba(201,162,39,.35);border-radius:12px;text-align:center;padding:.7rem .4rem}
.prayer-strip span{display:block;font-size:.7rem;letter-spacing:.1em;text-transform:uppercase;color:var(--goldsoft)}
.prayer-strip b{color:#fff;font-size:1rem}
.prayer-strip .is-jumuah{background:var(--gold);border-color:var(--gold)}
.prayer-strip .is-jumuah span{color:var(--green)}
.prayer-strip .is-jumuah b{color:var(--green)}
.pillars{background:#fff}
.programs{background:var(--cream)}
.program img{height:150px}
.stage{background:var(--cream)}
.team__media img{border-color:var(--gold)}
.quote{background:var(--gold)}
.quote p{color:var(--green)}
.quote span{color:rgba(28,43,39,.65)}
@media(max-width:960px){.hero__grid{grid-template-columns:1fr}.hero__media{height:260px}.prayer-strip{grid-template-columns:repeat(3,1fr)}}
"""

CSS_EDITORIAL = CSS_EMERALD.replace(
    "h1,h2,h3{font-family:'Iowan Old Style','Palatino Linotype',Palatino,Georgia,serif}",
    "h1,h2,h3{font-family:Georgia,'Times New Roman',serif}"
) + """
/* --- Sandstone Editorial: light, magazine-style, generous whitespace --- */
body{background:#f6f1e7}
.nav{background:rgba(246,241,231,.96);border-bottom:1px solid rgba(28,43,39,.12)}
.hero{text-align:left;background:none;color:var(--ink);max-width:1080px;margin:0 auto;padding:4rem 1.5rem 2rem}
.hero .eyebrow{color:var(--green2)}
.hero h1{font-size:clamp(2rem,4.4vw,3.2rem);line-height:1.15;color:var(--green);margin-bottom:1.2rem}
.hero__figure{margin:1.8rem 0;border-radius:18px;overflow:hidden}
.hero__figure img{width:100%;height:400px;object-fit:cover}
.hero .lead{color:#4a5550;max-width:680px;margin:0 auto 1.8rem;font-size:1.05rem;text-align:center}
.hero .btns{justify-content:center}
.btn--ink{background:var(--green);color:#fff}
.pillars{padding-top:2rem}
.pillar{background:#fffdf8;border:1px solid rgba(28,43,39,.1);box-shadow:none;border-radius:14px}
.pillar img{height:160px}
.pillar__tag{color:#9a7b1c}
.programs{background:#fffdf8;border-radius:24px;max-width:1120px;padding:3.5rem 1.5rem;border:1px solid rgba(28,43,39,.08)}
.program{background:#f6f1e7;border:0}
.vision{background:none;padding:3.5rem 1.5rem}
.stage{background:#fffdf8;border:1px solid rgba(28,43,39,.1)}
.team__media img{border:6px solid #fff;box-shadow:0 18px 40px -20px rgba(28,43,39,.4)}
.quote{background:#0b3d2e}
.quote p{color:#f0e2b6}
.quote span{color:#9db3a9}
.donate{background:var(--green)}
.footer{background:#0a2f24}
"""

# ---------------------------------------------------------------------------
# Assembly
# ---------------------------------------------------------------------------

THEMES = [
    ("demo1-emerald-heritage", "Emerald Heritage", "emerald", HERO_EMERALD, CSS_EMERALD,
     "Calm and timeless: warm cream, serif headings, deep-green hero with a gold star pattern."),
    ("demo2-grand-green", "Grand Green", "grand", HERO_GRAND, CSS_GRAND,
     "Bold flagship look: full deep-green site, gold serif typography, arched photography."),
    ("demo3-emerald-modern", "Emerald Modern", "modern", HERO_MODERN, CSS_MODERN,
     "Contemporary community-organisation feel: light, photo-led hero, bold sans-serif, green & gold."),
    ("demo4-ornamental", "Ornamental Classic", "ornament", HERO_ORNAMENT, CSS_ORNAMENT,
     "Green header with prayer-times strip, arched imagery, ornamental gold accents."),
    ("demo5-sandstone-editorial", "Sandstone Editorial", "editorial", HERO_EDITORIAL, CSS_EDITORIAL,
     "Light magazine style: sandstone background, serif headlines, large photography."),
]

SHELL = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title} — Al Nawawi Centre (theme demo)</title>
<meta name="robots" content="noindex,nofollow">
<style>{css}</style>
</head>
<body>
{nav}
{hero}
{pillars}
{programs}
{vision}
{team}
{quote}
{donate}
{footer}
<script>
document.querySelectorAll('.nav a[href^="#"]').forEach(function(a){{
  a.addEventListener('click',function(){{document.querySelector('.nav__links').classList.remove('open');}});
}});
</script>
</body>
</html>
"""


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    for slug, title, key, hero, css, desc in THEMES:
        d = OUT / slug
        (d / "assets").mkdir(parents=True)
        html = SHELL.format(
            title=escape(title), css=css, nav=NAV, hero=hero,
            pillars=PILLARS, programs=PROGRAMS, vision=VISION, team=TEAM,
            quote=QUOTE, donate=DONATE, footer=FOOTER,
        )
        (d / "index.html").write_text(html, encoding="utf-8")
        # copy only the assets referenced by this theme
        for img in set(__import__("re").findall(r'assets/([a-z0-9\-\.]+)', html)):
            src = ASSETS / img
            if src.exists():
                shutil.copy2(src, d / "assets" / img)
        print(f"built {slug}")


if __name__ == "__main__":
    build()
