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

HERO_NUR = """
<header class="hero hero--nur" id="top">
  <div class="nur-sky" aria-hidden="true">
    <span class="nur-star s1"></span><span class="nur-star s2"></span><span class="nur-star s3"></span>
    <span class="nur-star s4"></span><span class="nur-star s5"></span><span class="nur-star s6"></span>
    <div class="nur-glow"></div>
    <svg class="nur-dome" viewBox="0 0 1200 220" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
      <g fill="none" stroke="#c9a227" stroke-width="2">
        <path d="M180 220 V150 Q180 96 240 96 Q300 96 300 150 V220" />
        <path d="M240 96 V64" /><circle cx="240" cy="56" r="7" />
        <path d="M900 220 V150 Q900 96 960 96 Q1020 96 1020 150 V220" />
        <path d="M960 96 V64" /><circle cx="960" cy="56" r="7" />
        <path d="M480 220 V110 Q480 30 600 30 Q720 30 720 110 V220" />
        <path d="M600 30 V-10" /><circle cx="600" cy="-16" r="9" />
      </g>
    </svg>
  </div>
  <div class="nur-inner">
    <p class="eyebrow">بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ</p>
    <h1 class="nur-type"><span id="typed"></span><span class="caret">|</span></h1>
    <p class="lead">Masjid Imam Nawawi — a state-of-the-art mosque, Shari&rsquo;ah college, research
       institute and community hub for Sydney&rsquo;s west. Headed by the Grand Mufti of Australia,
       Professor Dr Ibrahim Abu Muhammad.</p>
    <div class="btns">
      <a class="btn btn--gold" href="#donate">Support the vision</a>
      <a class="btn btn--ghost" href="#programs">Weekly programs</a>
    </div>
    <div class="nur-prayer" id="nur-prayer">
      <div class="nur-prayer__next">
        <span>Next prayer</span>
        <b id="nur-next-name">—</b>
        <em id="nur-next-in">—</em>
      </div>
      <ul class="nur-prayer__list" id="nur-list"></ul>
    </div>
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

HERO_MINARET = """
<section class="chapter chapter--welcome" id="top">
  <p class="eyebrow">Al Nawawi Centre · Chester Hill, Sydney</p>
  <h1 class="minaret-h1">Faith, knowledge<br>&amp; community</h1>
  <p class="lead">We are building Masjid Imam Nawawi — a state-of-the-art mosque and community hub —
     and running weekly programs today: lessons, Qur&rsquo;an college and junior halaqat. Scroll to
     explore the vision.</p>
  <div class="btns">
    <a class="btn btn--ink" href="#donate">Support the vision</a>
    <a class="btn btn--ghost-ink" href="#pillars">Begin the journey ↓</a>
  </div>
  <div class="minaret-marquee" aria-hidden="true">
    <span>إِنَّ مَعَ الْعُسْرِ يُسْرًا &nbsp;·&nbsp; Faith &nbsp;·&nbsp; عِلْم &nbsp;·&nbsp; Knowledge &nbsp;·&nbsp; أُمَّة &nbsp;·&nbsp; Community &nbsp;·&nbsp; تَجْدِيد &nbsp;·&nbsp; Renewal &nbsp;·&nbsp; وَحْدَة &nbsp;·&nbsp; Unity &nbsp;·&nbsp;</span>
    <span>إِنَّ مَعَ الْعُسْرِ يُسْرًا &nbsp;·&nbsp; Faith &nbsp;·&nbsp; عِلْم &nbsp;·&nbsp; Knowledge &nbsp;·&nbsp; أُمَّة &nbsp;·&nbsp; Community &nbsp;·&nbsp; تَجْدِيد &nbsp;·&nbsp; Renewal &nbsp;·&nbsp; وَحْدَة &nbsp;·&nbsp; Unity &nbsp;·&nbsp;</span>
  </div>
</section>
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

CSS_NUR = CSS_EMERALD + """
/* --- Nur — Beacon of Light: dark, animated glow, live prayer countdown --- */
body{background:#04150f;color:#e8efe9}
.nav{background:rgba(4,21,15,.92);border-bottom:1px solid rgba(201,162,39,.25)}
.nav .brand{color:#fff}
.nav__links a{color:rgba(255,255,255,.85)}
.nav__links a:hover{color:var(--gold)}
.nav__cta{background:var(--gold);color:#04150f!important;font-weight:800;box-shadow:0 0 18px rgba(201,162,39,.45)}
.nav__toggle{color:#fff}
.hero--nur{position:relative;overflow:hidden;background:#04150f;padding:6.5rem 1.5rem 7rem;min-height:92vh;display:flex;align-items:center;justify-content:center}
.nur-sky{position:absolute;inset:0;pointer-events:none}
.nur-glow{position:absolute;left:50%;bottom:-18%;transform:translateX(-50%);width:900px;height:520px;border-radius:50%;
  background:radial-gradient(closest-side, rgba(201,162,39,.4), rgba(201,162,39,.12) 55%, transparent 75%);
  animation:nurPulse 7s ease-in-out infinite}
@keyframes nurPulse{0%,100%{opacity:.75;transform:translateX(-50%) scale(1)}50%{opacity:1;transform:translateX(-50%) scale(1.06)}}
.nur-dome{position:absolute;bottom:0;left:50%;transform:translateX(-50%);width:min(1100px,100%);height:auto;opacity:.8}
.nur-star{position:absolute;width:3px;height:3px;border-radius:50%;background:var(--goldsoft);opacity:.6;animation:nurTwinkle 4s ease-in-out infinite}
.nur-star.s1{top:12%;left:18%}.nur-star.s2{top:24%;left:70%;animation-delay:1.2s}
.nur-star.s3{top:8%;left:52%;animation-delay:2s;width:2px;height:2px}
.nur-star.s4{top:30%;left:34%;animation-delay:.6s;width:2px;height:2px}
.nur-star.s5{top:16%;left:84%;animation-delay:1.8s}
.nur-star.s6{top:36%;left:8%;animation-delay:2.6s;width:2px;height:2px}
@keyframes nurTwinkle{0%,100%{opacity:.25}50%{opacity:.9}}
.nur-star{animation-name:nurTwinkle}
.nur-inner{position:relative;text-align:center;max-width:820px}
.hero--nur .eyebrow{font-size:1.5rem;letter-spacing:.06em;margin-bottom:1.6rem;font-family:Georgia,serif}
.nur-type{font-family:'Iowan Old Style','Palatino Linotype',Palatino,Georgia,serif;font-weight:600;font-size:clamp(1.9rem,4.4vw,3.1rem);line-height:1.18;min-height:2.4em;color:#fff}
.caret{color:var(--gold);animation:nurBlink 1s steps(1) infinite;font-weight:400}
@keyframes nurBlink{50%{opacity:0}}
.hero--nur .lead{color:rgba(255,255,255,.8);max-width:640px;margin:0 auto 1.8rem}
.btn--gold{box-shadow:0 0 24px rgba(201,162,39,.4)}
.btn--ghost{border-color:rgba(201,162,39,.6);color:var(--goldsoft)}
.nur-prayer{margin:2.6rem auto 0;max-width:560px;background:rgba(255,255,255,.04);border:1px solid rgba(201,162,39,.35);border-radius:18px;backdrop-filter:blur(10px);padding:1.2rem 1.4rem;display:grid;grid-template-columns:auto 1fr;gap:1.2rem;align-items:center;text-align:left}
.nur-prayer__next span{display:block;font-size:.68rem;letter-spacing:.18em;text-transform:uppercase;color:var(--gold)}
.nur-prayer__next b{display:block;color:#fff;font-size:1.25rem;font-family:Georgia,serif}
.nur-prayer__next em{font-style:normal;color:var(--goldsoft);font-variant-numeric:tabular-nums;font-size:.95rem}
.nur-prayer__list{list-style:none;display:flex;gap:.7rem;justify-content:flex-end;flex-wrap:wrap}
.nur-prayer__list li{font-size:.72rem;color:rgba(255,255,255,.65);padding:.32rem .6rem;border-radius:8px;border:1px solid transparent}
.nur-prayer__list li.done{opacity:.4}
.nur-prayer__list li.active{border-color:var(--gold);color:var(--goldsoft)}
.eyebrow{color:var(--gold)}
.pillar,.program,.stage{background:rgba(255,255,255,.045);border:1px solid rgba(201,162,39,.3);box-shadow:none;backdrop-filter:blur(8px)}
.pillar h3,.program h3,.stage h3,.section-head h2,.programs h2,.vision h2,.team h2,.donate h2{color:var(--goldsoft)}
.pillar p,.program li,.stage p,.team p,.section-lead{color:var(--muted)}
.program li b{color:var(--goldsoft)}
.program li{border-bottom:1px dashed rgba(201,162,39,.25)}
.pillar__tag{color:var(--gold)}
.team__names span{background:rgba(255,255,255,.06);border-color:rgba(201,162,39,.3);color:var(--goldsoft)}
.team__media img{border-color:rgba(201,162,39,.5)}
.vision{background:#061d15;border-top:1px solid rgba(201,162,39,.25);border-bottom:1px solid rgba(201,162,39,.25)}
.vision .section-lead{color:rgba(255,255,255,.72)}
.stage p{color:rgba(255,255,255,.7)}
.quote{background:transparent;border-top:1px solid rgba(201,162,39,.3);border-bottom:1px solid rgba(201,162,39,.3)}
.quote p{color:var(--goldsoft);font-size:1.35rem}
.quote span{color:var(--muted)}
.donate{background:#061d15;border-top:1px solid rgba(201,162,39,.3)}
.donate__bank{box-shadow:0 0 40px rgba(201,162,39,.15)}
.donate__bank .btn{background:var(--gold);color:#04150f;font-weight:800;box-shadow:0 0 22px rgba(201,162,39,.4)}
.footer{background:#020d08}
@media(prefers-reduced-motion:reduce){.nur-glow,.nur-star,.caret{animation:none}}
"""

JS_NUR = """
(function(){
  var phrase='A new home for Islam in Australia.';
  var t=document.getElementById('typed');
  if(t){var i=0;(function type(){if(i<=phrase.length){t.textContent=phrase.slice(0,i);i++;setTimeout(type,55);}})();}
  // Live next-prayer countdown (Sydney-typical static timetable for the demo)
  var prayers=[['Fajr',5,10],['Dhuhr',13,0],['Asr',15,30],['Maghrib',17,45],['Isha',19,15],['Jumuah',13,30,5]];
  var list=document.getElementById('nur-list');
  function render(){
    var now=new Date();
    var upcoming=prayers.filter(function(p){return p[3]==null||p[3]===now.getDay();})
                        .filter(function(p){var d=new Date(now.getFullYear(),now.getMonth(),now.getDate(),p[1],p[2]);return d>now;});
    if(!upcoming.length){var d=new Date(now.getFullYear(),now.getMonth(),now.getDate()+1,5,10);upcoming=[[prayers[0][0],5,10]];var target=d;}
    else{var p0=upcoming[0];var target=new Date(now.getFullYear(),now.getMonth(),now.getDate(),p0[1],p0[2]);}
    var name=upcoming[0][0];
    var diff=target-now;
    var h=Math.floor(diff/36e5),m=Math.floor(diff%36e5/6e4),s=Math.floor(diff%6e4/1e3);
    var nn=document.getElementById('nur-next-name');var ni=document.getElementById('nur-next-in');
    if(nn)nn.textContent=name;if(ni)ni.textContent='in '+String(h).padStart(2,'0')+':'+String(m).padStart(2,'0')+':'+String(s).padStart(2,'0');
    if(list){list.innerHTML='';prayers.forEach(function(p){var li=document.createElement('li');
      li.textContent=p[0]+' '+String(p[1]).padStart(2,'0')+':'+String(p[2]).padStart(2,'0');
      if(p[0]===name)li.className='active';list.appendChild(li);});}
    setTimeout(render,1000);
  }
  if(list)render();
})();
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

CSS_MINARET = CSS_EMERALD.replace(
    "h1,h2,h3{font-family:'Iowan Old Style','Palatino Linotype',Palatino,Georgia,serif}",
    "h1,h2,h3{font-family:Georgia,'Times New Roman',serif}"
) + """
/* --- The Minaret: split-screen scrollytelling, giant numerals, marquee --- */
body{background:#fbf8f1;color:var(--ink)}
.nav{background:rgba(251,248,241,.97);border-bottom:1px solid rgba(11,61,46,.12)}
.split{display:grid;grid-template-columns:40% 60%}
.panel{position:sticky;top:0;height:100vh;overflow:hidden;background:#07271d}
.panel__img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity .6s ease}
.panel__img.active{opacity:1}
.panel__shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(7,39,29,.15) 40%,rgba(7,39,29,.85) 100%)}
.panel__label{position:absolute;left:2rem;bottom:2rem;color:#fff;font-family:Georgia,serif;font-size:1.05rem}
.panel__label small{display:block;color:var(--gold);letter-spacing:.2em;text-transform:uppercase;font-family:system-ui,sans-serif;font-size:.7rem;margin-bottom:.3rem}
.chapters{padding:0 3rem}
.chapters > section{min-height:100vh;display:flex;flex-direction:column;justify-content:center;padding:4rem 0;border-bottom:1px solid rgba(11,61,46,.1);position:relative}
.chapters .chapter--welcome{min-height:auto;padding:5rem 0 3rem;border-bottom:0}
.minaret-h1{font-size:clamp(2.6rem,5.2vw,4.4rem);line-height:1.08;color:var(--green);font-weight:600;letter-spacing:-.02em}
.chapter--welcome .lead{max-width:520px;color:#4a5550;text-align:left;margin:1.2rem 0 1.6rem;font-size:1.05rem}
.chapter--welcome .eyebrow{color:var(--green2)}
.chapter--welcome .btns{justify-content:flex-start}
.chapters .section-head{margin:0 0 2rem;text-align:left;max-width:600px}
.chapters .section-head h2,.chapters .programs h2,.chapters .vision h2{font-size:clamp(1.8rem,3.4vw,2.6rem)}
.chapters .pillar-grid,.chapters .program-grid{grid-template-columns:1fr;gap:1.2rem}
.chapters .pillar,.chapters .program{flex-direction:row;background:none;box-shadow:none;border:0;border-top:1px solid rgba(11,61,46,.14);border-radius:0;padding:1.2rem 0 0}
.chapters .pillar img,.chapters .program img{width:180px;height:120px;flex:none;border-radius:10px}
.chapters .pillar{align-items:center}
.chapters .pillar__tag{flex:0 0 92px}
.chapters .pillar h3{flex:1 1 230px;font-size:1.2rem}
.chapters .pillar p{flex:1.4 1 280px;font-size:.88rem}
.chapters .pillar p,.chapters .program p{font-size:.88rem}
.chapters .pillar{position:relative;padding-left:3.4rem}
.chapters .pillar::before{counter-increment:minaret;content:counter(minaret,decimal-leading-zero);position:absolute;left:0;top:.2rem;font-family:Georgia,serif;font-size:1.5rem;color:var(--gold)}
.chapters .pillar-grid{counter-reset:minaret}
.chapters .program{padding-left:0}
.chapters .program img{display:none}
.chapters .program__body{padding:0}
.chapters .program h3{font-size:1.2rem;color:var(--green)}
.chapters .program li{font-size:.9rem}
.chapters .stage-grid{grid-template-columns:repeat(2,1fr);gap:1rem;text-align:left}
.chapters .stage{background:none;border:0;border-top:1px solid rgba(11,61,46,.14);border-radius:0;padding:1rem 0 0}
.chapters .stage span{width:2rem;height:2rem;font-size:.9rem}
.chapters .vision{background:none;padding:0}
.chapters .team__grid{grid-template-columns:1fr;gap:1rem}
.chapters .team__media{display:none}
.chapters .team{padding:0}
.chapters .team h2{font-size:clamp(1.8rem,3.4vw,2.6rem)}
.chapters .team p{color:#4a5550}
.chapters .donate{background:var(--green);border-radius:18px;padding:2.5rem 2rem;color:#fff}
.chapters .donate__inner{grid-template-columns:1fr;gap:1.5rem}
.chapters .donate__bank{background:rgba(255,255,255,.08);border-color:rgba(201,162,39,.5)}
.chapters .donate__bank .btn{background:var(--gold);color:var(--green)}
.chapters .quote{display:none}
.chapters .eyebrow{color:var(--green2)}
.chapters .section-head h2,.chapters .team h2{color:var(--green)}
.chapters .section-lead{color:#4a5550}
.minaret-marquee{overflow:hidden;white-space:nowrap;border-top:1px solid rgba(11,61,46,.14);border-bottom:1px solid rgba(11,61,46,.14);margin-top:2.2rem;padding:.7rem 0;font-size:.85rem;color:var(--green)}
.minaret-marquee span{display:inline-block;animation:marq 30s linear infinite}
.minaret-marquee span:nth-child(2){visibility:hidden}
@keyframes marq{from{transform:translateX(0)}to{transform:translateX(-100%)}}
.footer{grid-column:1/-1;background:#07271d}
.footer .footer__cols,.footer .footer__bottom{max-width:none;margin:0 3rem}
@media(max-width:900px){
  .split{grid-template-columns:1fr}
  .panel{display:none}
  .chapters{padding:0 1.25rem}
  .chapter{min-height:auto;padding:3rem 0}
  .footer .footer__cols,.footer .footer__bottom{margin:0 1.25rem}
}
"""

JS_MINARET = """
(function(){
  var map={
    'pillars':['assets/img-community.jpg','Our Centre','01'],
    'programs':['assets/hero-rugs.jpg','Weekly Programs','02'],
    'vision':['assets/img-masjid-render.jpg','The Journey','03'],
    'team':['assets/team-mufti.png','Our Team','04'],
    'donate':['assets/img-library.jpg','Build the Legacy','05'],
    'top':['assets/img-youth.jpg','Welcome','00']
  };
  var panel=document.querySelector('.panel');
  if(!panel)return;
  Object.keys(map).forEach(function(id){
    var el=document.getElementById(id);if(!el)return;
    new IntersectionObserver(function(entries){
      entries.forEach(function(e){
        if(!e.isIntersecting)return;
        var m=map[id];
        panel.querySelectorAll('.panel__img').forEach(function(img){img.classList.remove('active');});
        var img=panel.querySelector('.panel__img[data-for="'+id+'"]');
        if(img)img.classList.add('active');
        var label=panel.querySelector('.panel__label');
        if(label)label.innerHTML='<small>Chapter '+m[2]+' / 05</small>'+m[1];
      });
    },{rootMargin:'-40% 0px -40% 0px'}).observe(el);
  });
})();
"""

# ---------------------------------------------------------------------------
# Assembly
# ---------------------------------------------------------------------------

def minaret_wrap(hero, sections):
    """Wrap the Minaret demo's sections in a sticky-panel + chapters split."""
    imgs = ["img-youth.jpg", "img-community.jpg", "hero-rugs.jpg", "img-masjid-render.jpg", "team-mufti.png", "img-library.jpg"]
    ids = ["top", "pillars", "programs", "vision", "team", "donate"]
    stack = "\n".join(
        f'<img class="panel__img{" active" if i == 0 else ""}" data-for="{ids[i]}" src="assets/{imgs[i]}" alt="">'
        for i in range(len(imgs))
    )
    panel = (
        '<aside class="panel" aria-hidden="true">'
        + stack
        + '<div class="panel__shade"></div>'
        + '<div class="panel__label"><small>Chapter 00 / 05</small>Welcome</div>'
        + "</aside>"
    )
    chapters = "<div class=\"chapters\">" + hero + sections + "</div>"
    return '<div class="split">' + panel + chapters + "</div>"


MINARET_WRAP = minaret_wrap

THEMES = [
    ("demo1-emerald-heritage", "Emerald Heritage", "emerald", HERO_EMERALD, CSS_EMERALD, None, None, None,
     "Calm and timeless: warm cream, serif headings, deep-green hero with a gold star pattern."),
    ("demo2-grand-green", "Grand Green", "grand", HERO_GRAND, CSS_GRAND, None, None, None,
     "Bold flagship look: full deep-green site, gold serif typography, arched photography."),
    ("demo3-nur-beacon", "Nur — Beacon of Light", "nur", HERO_NUR, CSS_NUR, JS_NUR, None, None,
     "Dark emerald night sky: animated glow, dome silhouette, typewriter headline and a live next-prayer countdown."),
    ("demo4-ornamental", "Ornamental Classic", "ornament", HERO_ORNAMENT, CSS_ORNAMENT, None, None, None,
     "Green header with prayer-times strip, arched imagery, ornamental gold accents."),
    ("demo5-the-minaret", "The Minaret", "minaret", HERO_MINARET, CSS_MINARET, JS_MINARET, None, MINARET_WRAP,
     "Split-screen scrollytelling: sticky photo panel swaps as you scroll chapters with giant gold numerals and an Arabic marquee."),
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
{body}
<script>
document.querySelectorAll('.nav a[href^="#"]').forEach(function(a){{
  a.addEventListener('click',function(){{document.querySelector('.nav__links').classList.remove('open');}});
}});
</script>
{js}
</body>
</html>
"""


def compose(slug_key, hero, sections):
    """Default composition: hero, then sections in order."""
    return hero + sections


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    for slug, title, key, hero, css, js, extra, wrap, desc in THEMES:
        d = OUT / slug
        (d / "assets").mkdir(parents=True)
        sections = (
            f"{PILLARS}{PROGRAMS}{VISION}{TEAM}{QUOTE}{DONATE}"
        )
        if wrap:
            body = wrap(hero, sections) + FOOTER
        else:
            body = compose(key, hero, sections) + FOOTER
        html = SHELL.format(
            title=escape(title), css=css, nav=NAV, body=body,
            js=f"<script>{js}</script>" if js else "",
        )
        (d / "index.html").write_text(html, encoding="utf-8")
        # copy only the assets referenced by this theme
        for img in set(__import__("re").findall(r'assets/([a-z0-9\-\.]+)', html)):
            src = ASSETS / img
            if src.exists():
                shutil.copy2(src, d / "assets" / img)
        print(f"built {slug} — {desc}")


if __name__ == "__main__":
    build()
