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
  <a class="brand" href="#top"><img src="assets/logo-colour.jpg" alt="Al Nawawi Centre" class="brand__logo"></a>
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

HERO_MIA = """
<header class="hero hero--mia" id="top">
  <div class="mia-hero__media"><img src="assets/hero-mosque.jpg" alt=""></div>
  <div class="mia-hero__overlay"></div>
  <div class="mia-hero__content">
    <p class="mia-eyebrow">Al Nawawi Centre · Chester Hill, Sydney</p>
    <h1>A new home for <span>Islamic learning</span> in Australia</h1>
    <p class="mia-lead">From the alphabet of Arabic to the stations of the heart — an education
       and community centre in Chester Hill, built as an unprecedented vision
       for the Muslims of Australia.</p>
    <div class="mia-btns">
      <a class="mia-btn mia-btn--sage" href="#programs">Begin the journey &rarr;</a>
      <a class="mia-btn mia-btn--dark" href="#donate">&#9825; Donate</a>
    </div>
  </div>
  <a class="mia-prayer" href="#programs">
    <p class="mia-prayer__status"><span class="mia-live"></span>Next Athan &mdash; <b id="mia2-next-name">&mdash;</b> &middot; in <b id="mia2-next-in">&mdash;</b></p>
    <div class="mia-prayer__row" id="mia2-row"></div>
    <p class="mia-prayer__note">Jumu&rsquo;ah 1:15 PM &amp; 2:30 PM &middot; 10 Gurney Rd, Chester Hill</p>
  </a>
</header>
"""

HERO_MIA2 = """
<header class="hero hero--mia hero--mia2" id="top">
  <div class="mia-hero__media"><img src="assets/img-masjid-render.jpg" alt=""></div>
  <div class="mia-hero__overlay"></div>
  <div class="mia-hero__content">
    <p class="mia-eyebrow">Al Nawawi Centre · Chester Hill, Sydney</p>
    <h1>Here, the vision <span>takes shape.</span></h1>
    <p class="mia-lead">A state-of-the-art mosque, a Shari&rsquo;ah college, an institute for Islamic
       thought and a home for youth and women — serving Sydney&rsquo;s west for generations to come.</p>
    <div class="mia-btns">
      <a class="mia-btn mia-btn--sage" href="#programs">See what&rsquo;s on &rarr;</a>
      <a class="mia-btn mia-btn--dark" href="#donate">&#9825; Donate</a>
    </div>
  </div>
  <a class="mia-prayer" href="#programs">
    <p class="mia-prayer__status"><span class="mia-live"></span>Next Athan &mdash; <b id="mia5-next-name">&mdash;</b> &middot; in <b id="mia5-next-in">&mdash;</b></p>
    <div class="mia-prayer__row" id="mia5-row"></div>
    <p class="mia-prayer__note">Jumu&rsquo;ah 1:15 PM &amp; 2:30 PM &middot; 10 Gurney Rd, Chester Hill</p>
  </a>
</header>
"""

MIA_PATHS = """
<section class="mia-paths" id="paths">
  <div class="mia-paths__head">
    <p class="mia-eyebrow">Find your place</p>
    <h2>What are you <span class="hl-v">looking for?</span></h2>
    <p class="mia-sub">Whoever you are, there is a place for you here. Choose a path to see what&rsquo;s on.</p>
  </div>
  <div class="mia-paths__grid">
    <a class="mia-path" href="#programs"><span class="mia-path__icon">&#9678;</span><h3>Adults</h3><p>Weekly lessons and halaqat in English and Arabic.</p><span class="mia-path__more">Explore &rarr;</span></a>
    <a class="mia-path" href="#programs"><span class="mia-path__icon">&#9790;</span><h3>Sisters</h3><p>Classes, seminars and programs for women, by women.</p><span class="mia-path__more">Explore &rarr;</span></a>
    <a class="mia-path" href="#programs"><span class="mia-path__icon">&#10022;</span><h3>Youth</h3><p>Halaqat, sports and mentoring for teens.</p><span class="mia-path__more">Explore &rarr;</span></a>
    <a class="mia-path" href="#programs"><span class="mia-path__icon">&#9728;</span><h3>Children</h3><p>Qur&rsquo;an college for kids — all levels welcome.</p><span class="mia-path__more">Explore &rarr;</span></a>
  </div>
</section>
"""

MIA_CLASSES = """
<section class="mia-classes" id="paths">
  <div class="mia-classes__head">
    <p class="mia-eyebrow">Find your place</p>
    <h2>What are you looking for?</h2>
    <p class="mia-sub">Pick a path &mdash; each one has its own weekly classes. Everyone is welcome.</p>
  </div>
  <div class="mia-tabs" role="tablist">
    <button class="mia-tab active" data-panel="brothers" type="button">Brothers</button>
    <button class="mia-tab" data-panel="sisters" type="button">Sisters</button>
    <button class="mia-tab" data-panel="youth" type="button">Youth</button>
    <button class="mia-tab" data-panel="children" type="button">Children</button>
  </div>

  <div class="mia-panel active" id="panel-brothers">
    <article class="mia-class">
      <h3>Afterlife Series</h3>
      <p>A journey through the hereafter &mdash; open to all: men, women and children.</p>
      <span class="mia-class__meta">Saturdays &middot; after Maghrib &middot; English</span>
    </article>
    <article class="mia-class">
      <h3>Mercy to the Worlds</h3>
      <p>Step into the life of the Prophet &#65018; whose mercy transformed enemies into companions.</p>
      <span class="mia-class__meta">Saturdays &middot; after Isha &middot; English</span>
    </article>
    <article class="mia-class">
      <h3>Grand Questions of Existence</h3>
      <p>As-asa&rsquo;il al-wujud al-kubra &mdash; the great questions of existence, in Arabic.</p>
      <span class="mia-class__meta">Sundays &middot; after Maghrib &middot; Arabic</span>
    </article>
  </div>

  <div class="mia-panel" id="panel-sisters">
    <article class="mia-class">
      <h3>Path of Light</h3>
      <p>Weekly tafsir lesson in Arabic &mdash; a sisterhood of study and reflection.</p>
      <span class="mia-class__meta">Saturdays &middot; 2&ndash;4pm &middot; Arabic &middot; 18+</span>
    </article>
    <article class="mia-class">
      <h3>Deen Unlocked</h3>
      <p>Your easy path to Islamic studies &mdash; foundations of faith made accessible.</p>
      <span class="mia-class__meta">Sundays &middot; 10:30am&ndash;12pm &middot; English</span>
    </article>
    <article class="mia-class">
      <h3>Sisters Halaqa</h3>
      <p>Tafsir, spirituality and contemporary social issues &mdash; taught for women, by women.</p>
      <span class="mia-class__meta">Fortnightly Saturdays &middot; 10:30am&ndash;12pm</span>
    </article>
  </div>

  <div class="mia-panel" id="panel-youth">
    <article class="mia-class">
      <h3>Girls Halaqa for Teens</h3>
      <p>Talks, sports and activities &mdash; a space for teenage girls to grow together.</p>
      <span class="mia-class__meta">Fortnightly &middot; weekends</span>
    </article>
    <article class="mia-class">
      <h3>Boys Halaqa for Teens</h3>
      <p>A fortnightly halaqa group connecting teenage boys with mentors and mates.</p>
      <span class="mia-class__meta">Fortnightly &middot; WhatsApp group</span>
    </article>
    <article class="mia-class">
      <h3>Circle of Light</h3>
      <p>Allah&rsquo;s Names, Attributes and Iman &mdash; paired with self-development through fitness.</p>
      <span class="mia-class__meta">Fortnightly Saturdays</span>
    </article>
  </div>

  <div class="mia-panel" id="panel-children">
    <article class="mia-class">
      <h3>Qur&rsquo;an College &mdash; Kids</h3>
      <p>Segregated classes for all levels &mdash; focus on fluency, memorisation and tajweed.</p>
      <span class="mia-class__meta">Weekly &middot; all levels &middot; boys &amp; girls</span>
    </article>
    <article class="mia-class">
      <h3>Junior Halaqa</h3>
      <p>Weekend halaqat and activities for primary-age children in a safe, fun setting.</p>
      <span class="mia-class__meta">Fortnightly Saturdays</span>
    </article>
    <a class="mia-class mia-class--cta" href="#contact">
      <h3>New to the Centre?</h3>
      <p>Reach out and we&rsquo;ll help you find the right class for your child.</p>
      <span class="mia-class__meta">Contact us &rarr;</span>
    </a>
  </div>
</section>
"""

MIA_WEEK = """
<section class="mia-week" id="week">
  <div class="mia-week__head">
    <p class="mia-eyebrow">This week at the Centre</p>
    <h2>Your week, <span class="hl-t">planned</span></h2>
    <p class="mia-sub">A snapshot of what&rsquo;s on over the next seven days. Times may vary &mdash; contact us for the latest.</p>
  </div>
  <div class="mia-week__grid">
    <div class="mia-day" data-day="1"><span class="mia-day__name">Mon</span><p class="mia-day__quiet">&mdash;</p></div>
    <div class="mia-day" data-day="2"><span class="mia-day__name">Tue</span><p class="mia-day__quiet">&mdash;</p></div>
    <div class="mia-day" data-day="3"><span class="mia-day__name">Wed</span><p class="mia-day__quiet">&mdash;</p></div>
    <div class="mia-day" data-day="4"><span class="mia-day__name">Thu</span><p class="mia-day__quiet">&mdash;</p></div>
    <div class="mia-day" data-day="5">
      <span class="mia-day__name">Fri</span>
      <div class="mia-day__ev"><b>Jumu&rsquo;ah</b><em>1:15pm &amp; 2:30pm</em></div>
    </div>
    <div class="mia-day" data-day="6">
      <span class="mia-day__name">Sat</span>
      <div class="mia-day__ev"><b>Path of Light</b><em>2&ndash;4pm &middot; Arabic</em></div>
      <div class="mia-day__ev"><b>Afterlife Series</b><em>after Maghrib</em></div>
      <div class="mia-day__ev"><b>Mercy to the Worlds</b><em>after Isha</em></div>
    </div>
    <div class="mia-day" data-day="0">
      <span class="mia-day__name">Sun</span>
      <div class="mia-day__ev"><b>Qur&rsquo;an College</b><em>all levels &middot; kids &amp; adults</em></div>
      <div class="mia-day__ev"><b>Deen Unlocked</b><em>10:30am&ndash;12pm</em></div>
    </div>
  </div>
  <p class="mia-week__note">Fortnightly: Sisters Halaqa &middot; Circle of Light &middot; Girls &amp; Boys Halaqa for Teens</p>
</section>
"""

MIA_SUPPORTERS = """
<section class="mia-supporters" id="supporters">
  <div class="mia-supporters__head">
    <p class="mia-eyebrow">Community partners</p>
    <h2>Our <span class="hl-b">supporters</span></h2>
    <p class="mia-sub">Al Nawawi Centre is built by the community, for the community &mdash; with the help
       of local businesses and families who believe in this vision.</p>
  </div>
  <div class="mia-supporters__grid">
    <div class="mia-supporter"><span>Your logo here</span></div>
    <div class="mia-supporter"><span>Your logo here</span></div>
    <div class="mia-supporter"><span>Your logo here</span></div>
    <div class="mia-supporter"><span>Your logo here</span></div>
    <div class="mia-supporter"><span>Your logo here</span></div>
    <div class="mia-supporter"><span>Your logo here</span></div>
  </div>
  <div class="mia-supporters__cta">
    <a class="mia-btn mia-btn--dark" href="#contact">Become a supporter</a>
  </div>
</section>
"""

MIA_CONNECT = """
<section class="mia-connect" id="connect">
  <div class="mia-connect__inner">
    <div class="mia-connect__text">
      <p class="mia-eyebrow">Never miss a moment</p>
      <h2>Stay <span class="hl-t">connected</span></h2>
      <p class="mia-sub">Programs, events and announcements &mdash; straight to your phone.
         Join the community channels and never miss what&rsquo;s on.</p>
      <div class="mia-connect__btns">
        <a class="mia-btn mia-btn--wa" href="https://wa.me/" target="_blank" rel="noopener">
          <svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm5.2 14.2c-.2.6-1.2 1.2-1.7 1.2-.4.1-1 .1-1.6-.1-.4-.1-.9-.3-1.5-.5-2.6-1.1-4.3-3.7-4.4-3.9-.1-.2-1-1.4-1-2.6 0-1.2.6-1.8.9-2 .2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.8 2c.1.2.1.4 0 .6l-.4.6c-.2.2-.4.4-.2.7.2.3.8 1.3 1.7 2.1 1.2 1 2.1 1.4 2.4 1.5.3.1.5.1.7-.1l1-1.2c.2-.2.4-.2.6-.1l2 1c.3.1.5.2.5.4.1.1.1.7-.1 1.2Z"/></svg>
          Join on WhatsApp
        </a>
        <a class="mia-btn mia-btn--dark" href="#contact">Contact the Centre</a>
      </div>
    </div>
    <div class="mia-connect__cards">
      <a class="mia-connect__card" href="https://wa.me/" target="_blank" rel="noopener"><b class="ic-wa"><svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm5.2 14.2c-.2.6-1.2 1.2-1.7 1.2-.4.1-1 .1-1.6-.1-.4-.1-.9-.3-1.5-.5-2.6-1.1-4.3-3.7-4.4-3.9-.1-.2-1-1.4-1-2.6 0-1.2.6-1.8.9-2 .2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.8 2c.1.2.1.4 0 .6l-.4.6c-.2.2-.4.4-.2.7.2.3.8 1.3 1.7 2.1 1.2 1 2.1 1.4 2.4 1.5.3.1.5.1.7-.1l1-1.2c.2-.2.4-.2.6-.1l2 1c.3.1.5.2.5.4.1.1.1.7-.1 1.2Z"/></svg>WhatsApp</b><span>Daily updates, reminders &amp; the community group</span></a>
      <a class="mia-connect__card" href="#"><b class="ic-fb"><svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true"><path d="M13.5 22v-8h2.7l.4-3.1h-3.1V8.9c0-.9.3-1.5 1.6-1.5H17V4.6c-.3 0-1.2-.1-2.3-.1-2.3 0-3.9 1.4-3.9 4v2.4H8v3.1h2.8V22h2.7Z"/></svg>Facebook</b><span>News, live streams &amp; event pages</span></a>
      <a class="mia-connect__card" href="#"><b class="ic-ig"><svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true"><path d="M12 2.2c3.2 0 3.6 0 4.9.1 1.2.1 1.8.2 2.2.4.6.2 1 .5 1.4.9.4.4.7.8.9 1.4.2.4.4 1 .4 2.2.1 1.3.1 1.7.1 4.8s0 3.5-.1 4.8c0 1.2-.2 1.8-.4 2.2-.2.6-.5 1-.9 1.4-.4.4-.8.7-1.4.9-.4.2-1 .4-2.2.4-1.3.1-1.7.1-4.9.1s-3.6 0-4.9-.1c-1.2-.1-1.8-.2-2.2-.4-.6-.2-1-.5-1.4-.9-.4-.4-.7-.8-.9-1.4-.2-.4-.4-1-.4-2.2-.1-1.3-.1-1.7-.1-4.8s0-3.5.1-4.8c0-1.2.2-1.8.4-2.2.2-.6.5-1 .9-1.4.4-.4.8-.7 1.4-.9.4-.2 1-.4 2.2-.4 1.3-.1 1.7-.1 4.9-.1Zm0 1.8c-3.1 0-3.5 0-4.7.1-1.1.1-1.5.2-1.9.3-.5.2-.8.4-1.1.7-.3.3-.5.6-.7 1.1-.1.4-.3.8-.3 1.9-.1 1.2-.1 1.6-.1 4.7s0 3.5.1 4.7c.1 1.1.2 1.5.3 1.9.2.5.4.8.7 1.1.3.3.6.5 1.1.7.4.1.8.3 1.9.3 1.2.1 1.6.1 4.7.1s3.5 0 4.7-.1c1.1-.1 1.5-.2 1.9-.3.5-.2.8-.4 1.1-.7.3-.3.5-.6.7-1.1.1-.4.3-.8.3-1.9.1-1.2.1-1.6.1-4.7s0-3.5-.1-4.7c-.1-1.1-.2-1.5-.3-1.9-.2-.5-.4-.8-.7-1.1-.3-.3-.6-.5-1.1-.7-.4-.1-.8-.3-1.9-.3-1.2-.1-1.6-.1-4.7-.1Zm0 3.1a4.9 4.9 0 1 1 0 9.8 4.9 4.9 0 0 1 0-9.8Zm0 1.8a3.1 3.1 0 1 0 0 6.2 3.1 3.1 0 0 0 0-6.2Zm5.2-2.9a1.2 1.2 0 1 1 0 2.4 1.2 1.2 0 0 1 0-2.4Z"/></svg>Instagram</b><span>Photos &amp; stories from the Centre</span></a>
      <a class="mia-connect__card" href="#"><b class="ic-yt"><svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true"><path d="M23 7.5s-.2-1.6-.9-2.3c-.9-.9-1.9-.9-2.3-1C16.6 4 12 4 12 4s-4.6 0-7.8.2c-.4.1-1.4.1-2.3 1-.7.7-.9 2.3-.9 2.3S1 9.4 1 11.3v1.4c0 1.9.2 3.8.2 3.8s.2 1.6.9 2.3c.9.9 2 .9 2.5 1 1.8.2 7.4.2 7.4.2s4.6 0 7.8-.2c.4-.1 1.4-.1 2.3-1 .7-.7.9-2.3.9-2.3s.2-1.9.2-3.8v-1.4c0-1.9-.2-3.8-.2-3.8ZM9.8 14.9V8.6l6.2 3.2-6.2 3.1Z"/></svg>YouTube</b><span>Lectures &amp; khutbah archive</span></a>
    </div>
  </div>
</section>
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

HERO_ANDALUS = """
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

PILLARS = """
<section class="pillars" id="pillars">
  <div class="section-head">
    <p class="eyebrow">Our Centre</p>
    <h2>Four pillars of the <span class="hl-l">vision</span></h2>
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
      <img src="assets/img-wudu.jpg" alt="Research library" loading="lazy">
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
    <h2>Weekly programs for <span class="hl-b">every age</span></h2>
    <p class="section-lead">Lessons in English and Arabic, Qur&rsquo;an college for all levels, and halaqat
       for kids and teens — everyone is welcome.</p>
  </div>
  <div class="program-grid">
    <article class="program">
      <img src="assets/hero-mosque.jpg" alt="Adult lessons" loading="lazy">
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
      <img src="assets/img-college.jpg" alt="Qur'an college" loading="lazy">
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
      <img class="footer__logo" src="assets/logo-colour-footer.png" alt="Al Nawawi Centre logo">
      <p>An unprecedented vision to support the growth of Islam in Australia —
         Al Nawawi Centre, a state-of-the-art learning and community hub.</p>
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

CSS_MIA = CSS_EMERALD + r"""
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Inter:wght@300;400;500;600;700&family=Reem+Kufi:wght@400;500;600&display=swap');
/* --- MIA Immersive: deep-green photographic hero, sage CTAs, live prayer strip --- */
:root{--mia-bg:#052B33;--mia-ink:#EAF1EC;--mia-sage:#068FAE;--mia-sage-2:#35C1D7;--mia-line:rgba(255,255,255,.12)}
body{background:var(--mia-bg);color:var(--mia-ink);font-family:Inter,system-ui,sans-serif}
h1,h2,h3{font-family:Outfit,Inter,sans-serif;letter-spacing:-.015em}
.nav{background:rgba(5,43,51,.9);border-bottom:1px solid var(--mia-line);backdrop-filter:blur(10px)}
.nav .brand{color:#fff;font-family:Outfit,sans-serif;font-weight:600}
.nav__links a{color:rgba(255,255,255,.85);font-size:.82rem;letter-spacing:.02em}
.nav__links a:hover{color:var(--mia-sage-2)}
.nav__cta{background:var(--mia-sage);color:#fff!important;border-radius:999px;font-weight:600}
.hero--mia{position:relative;min-height:100vh;display:flex;align-items:center;justify-content:center;background:var(--mia-bg);padding:0 0 150px}
.mia-hero__media{position:absolute;inset:0}
.mia-hero__media img{width:100%;height:100%;object-fit:cover}
.mia-hero__overlay{position:absolute;inset:0;background:linear-gradient(180deg,rgba(5,43,51,.86) 0%,rgba(5,43,51,.62) 45%,rgba(5,43,51,.92) 100%)}
.mia-hero__content{position:relative;text-align:center;max-width:780px;padding:2rem 1.5rem 0}
.mia-eyebrow{color:var(--mia-sage-2);text-transform:uppercase;letter-spacing:.22em;font-size:.72rem;font-weight:600;margin-bottom:1.1rem}
.hero--mia h1{color:#fff;font-weight:700;font-size:clamp(2.5rem,5.6vw,4.2rem);line-height:1.04;margin:0 0 1rem}
.hero--mia h1 span{display:block;color:var(--mia-sage-2);font-weight:600}
.mia-lead{color:rgba(255,255,255,.82);font-size:1.02rem;line-height:1.65;max-width:560px;margin:0 auto 1.9rem;font-weight:300}
.mia-btns{display:flex;gap:.9rem;justify-content:center;flex-wrap:wrap}
.mia-btn{display:inline-flex;align-items:center;gap:.6rem;padding:1rem 2rem;border-radius:999px;font-size:.8rem;font-weight:600;letter-spacing:.14em;text-transform:uppercase;transition:transform .15s ease, background .15s ease}
.mia-btn:hover{transform:translateY(-2px)}
.mia-btn--sage{background:var(--mia-sage);color:#fff}
.mia-btn--sage:hover{background:var(--mia-sage-2)}
.mia-btn--dark{background:rgba(2,23,28,.7);color:#fff;border:1px solid rgba(255,255,255,.18)}
.mia-prayer{position:absolute;left:0;right:0;bottom:0;display:block;background:rgba(2,23,28,.88);backdrop-filter:blur(8px);border-top:1px solid var(--mia-line);padding:1rem 1.5rem 1.1rem;text-align:left}
.mia-prayer__status{color:var(--mia-sage-2);text-transform:uppercase;letter-spacing:.18em;font-size:.66rem;margin-bottom:.55rem}
.mia-prayer__status b{color:#fff;font-weight:600;letter-spacing:.02em;text-transform:none;font-size:.9rem}
.mia-live{display:inline-block;width:7px;height:7px;border-radius:50%;background:#3ED3E0;margin-right:.5rem;animation:miaPulse 2s infinite}
@keyframes miaPulse{0%,100%{opacity:.4}50%{opacity:1}}
.mia-prayer__row{display:grid;grid-template-columns:repeat(5,1fr);gap:.8rem;max-width:640px;margin:0 auto}
.mia-prayer__row .mp{text-align:center}
.mia-prayer__row .mp span{display:block;font-size:.64rem;letter-spacing:.14em;text-transform:uppercase;color:rgba(255,255,255,.55)}
.mia-prayer__row .mp b{color:rgba(255,255,255,.75);font-weight:500;font-size:.95rem;font-variant-numeric:tabular-nums}
.mia-prayer__row .mp.active b{color:var(--mia-sage-2);font-weight:700}
.mia-prayer__note{text-align:center;color:rgba(255,255,255,.55);font-size:.72rem;margin-top:.6rem;letter-spacing:.06em}
.mia-paths{padding:4.5rem 1.5rem 4rem;max-width:1080px;margin:0 auto}
.mia-paths__head{max-width:560px;margin:0 auto 2.2rem;text-align:center}
.mia-paths__head h2{color:#fff;font-size:clamp(1.7rem,3vw,2.3rem);margin-bottom:.6rem}
.mia-sub{color:rgba(255,255,255,.65);font-size:.92rem}
.mia-paths__grid{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.mia-path{background:rgba(255,255,255,.045);border:1px solid var(--mia-line);border-radius:18px;padding:1.6rem 1.2rem;text-align:center;display:flex;flex-direction:column;align-items:center;gap:.5rem;transition:transform .18s ease, border-color .18s ease}
.mia-path:hover{transform:translateY(-4px);border-color:var(--mia-sage)}
.mia-path__icon{font-size:1.4rem;color:var(--mia-sage-2)}
.mia-path h3{color:#fff;font-size:1.05rem}
.mia-path p{color:rgba(255,255,255,.6);font-size:.8rem;flex:1}
.mia-path__more{color:var(--mia-sage-2);font-size:.78rem;font-weight:600;letter-spacing:.06em}
.eyebrow{color:var(--mia-sage-2);letter-spacing:.2em}
.section-head h2,.programs h2,.vision h2,.team h2,.donate h2{color:#fff;font-family:Outfit,sans-serif}
.section-head h2{font-size:clamp(1.7rem,3vw,2.3rem)}
.section-lead,.pillar p,.program li,.stage p,.team p{color:rgba(255,255,255,.65)}
.pillar{background:rgba(255,255,255,.045);border:1px solid var(--mia-line);border-radius:18px;overflow:hidden}
.pillar img{height:160px;filter:saturate(.85)}
.pillar__tag{color:var(--mia-sage-2)}
.pillar h3{color:#fff;font-size:1.02rem}
.program{background:rgba(255,255,255,.045);border:1px solid var(--mia-line);border-radius:18px}
.program img{height:150px;filter:saturate(.85)}
.program h3{color:#fff}
.program li{border-bottom:1px dashed rgba(255,255,255,.14)}
.program li b{color:var(--mia-sage-2)}
.vision{background:#032229;border-top:1px solid var(--mia-line);border-bottom:1px solid var(--mia-line)}
.stage{background:rgba(255,255,255,.045);border:1px solid var(--mia-line);border-radius:18px}
.stage span{background:var(--mia-sage);color:#fff}
.stage h3{color:#fff}
.donate h2{color:#fff}
.team__media img{border-color:var(--mia-sage)}
.team__names span{background:rgba(255,255,255,.05);border-color:var(--mia-line);color:rgba(255,255,255,.75)}
.quote{background:#032229;border-top:1px solid var(--mia-line)}
.quote p{color:#fff;font-family:Outfit,sans-serif;font-weight:400;font-size:1.3rem}
.quote span{color:rgba(255,255,255,.5)}
.donate{background:#032229;border-top:1px solid var(--mia-line)}
.donate__bank{background:rgba(255,255,255,.05);border:1px solid var(--mia-line);border-radius:18px}
.donate__bank .btn{background:var(--mia-sage);color:#fff;font-weight:700;border-radius:999px}
.donate__bank .btn:hover{background:var(--mia-sage-2)}
.footer{background:#01171C}
.footer__logo{filter:none}
@media(max-width:900px){.mia-paths__grid{grid-template-columns:repeat(2,1fr)}}
@media(max-width:620px){.mia-paths__grid{grid-template-columns:1fr}.mia-prayer__row{gap:.3rem}}
"""


JS_MIA = """
(function(){
  var prayers=[['Fajr',5,10],['Jumuah',13,15],['Asr',15,30],['Maghrib',17,45],['Isha',19,15]];
  function tick(prefix){
    var now=new Date();
    var upcoming=prayers.filter(function(pp){return new Date(now.getFullYear(),now.getMonth(),now.getDate(),pp[1],pp[2])>now;});
    var name,next;
    if(!upcoming.length){name='Fajr';next=new Date(now.getFullYear(),now.getMonth(),now.getDate()+1,5,10);}
    else{name=upcoming[0][0];next=new Date(now.getFullYear(),now.getMonth(),now.getDate(),upcoming[0][1],upcoming[0][2]);}
    var diff=Math.max(0,next-now);
    var h=Math.floor(diff/36e5),m=Math.floor(diff%36e5/6e4),s=Math.floor(diff%6e4/1e3);
    var nn=document.getElementById(prefix+'-next-name');var ni=document.getElementById(prefix+'-next-in');
    if(nn)nn.textContent=name;if(ni)ni.textContent=(h>0?h+':':'')+String(m).padStart(2,'0')+':'+String(s).padStart(2,'0');
    var row=document.getElementById(prefix+'-row');
    if(row&&!row.dataset.done){
      row.dataset.done='1';
      prayers.forEach(function(pp){var d=document.createElement('div');d.className='mp';
        d.innerHTML='<span>'+pp[0]+'</span><b>'+String(pp[1]).padStart(2,'0')+':'+String(pp[2]).padStart(2,'0')+'</b>';
        if(pp[0]===name)d.classList.add('active');row.appendChild(d);});
    } else if(row){row.querySelectorAll('.mp').forEach(function(el){el.classList.toggle('active',el.querySelector('span').textContent===name);});}
    setTimeout(function(){tick(prefix);},1000);
  }
  if(document.getElementById('mia2-row'))tick('mia2');
  if(document.getElementById('mia5-row'))tick('mia5');
})();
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

CSS_MIA2 = CSS_MIA + r"""
/* --- MIA Soft: dark photographic hero, then alternating ivory content bands --- */
.mia-paths{background:var(--mia-bg)}
.pillars{background:#F4F1E8;color:#1c2b27}
.pillars .section-head h2{color:#0D2E27}
.pillars .section-lead,.pillar p{color:#56645f}
.pillar{background:#fff;border-color:rgba(5,43,51,.12)}
.pillar h3{color:#0D2E27}
.pillar__tag{color:#4e7d63}
.programs{background:var(--mia-bg)}
.vision{background:#F4F1E8;border-color:rgba(5,43,51,.12)}
.vision .section-head h2{color:#0D2E27}
.vision .section-lead,.stage p{color:#56645f}
.stage{background:#fff;border-color:rgba(5,43,51,.12)}
.team{background:#032229;border-top:1px solid var(--mia-line);border-bottom:1px solid var(--mia-line)}
.team .eyebrow{color:var(--mia-sage-2)}
.quote{background:#F4F1E8;border-top:1px solid rgba(5,43,51,.12)}
.quote p{color:#0D2E27}
.quote span{color:#56645f}
.donate{background:linear-gradient(135deg,#0A8FA8 0%,#076F84 100%)}
.donate p{color:rgba(255,255,255,.85)}
.donate__bank{background:rgba(255,255,255,.1);border-color:rgba(255,255,255,.25)}
.donate__bank .btn{background:#0D2E27;color:#fff}
"""


CSS_MIA_TABS = CSS_MIA + r"""

/* --- tabbed class browser + this-week strip + supporters + stay connected --- */
.mia-classes{padding:4.5rem 1.5rem 2.5rem;max-width:1080px;margin:0 auto}
.mia-classes__head{max-width:560px;margin:0 auto 2rem;text-align:center}
.mia-classes__head h2{color:#fff;font-size:clamp(1.7rem,3vw,2.3rem);margin-bottom:.6rem;font-family:Outfit,sans-serif}
.mia-classes .mia-sub{color:rgba(255,255,255,.65);font-size:.92rem}
.mia-tabs{display:flex;gap:.6rem;justify-content:center;flex-wrap:wrap;margin-bottom:1.8rem}
.mia-tab{background:rgba(255,255,255,.05);border:1px solid var(--mia-line);color:rgba(255,255,255,.75);padding:.7rem 1.6rem;border-radius:999px;font-size:.8rem;font-weight:600;letter-spacing:.1em;text-transform:uppercase;cursor:pointer;transition:all .18s ease;font-family:Inter,sans-serif}
.mia-tab:hover{border-color:var(--mia-sage);color:#fff}
.mia-tab.active{background:var(--mia-sage);border-color:var(--mia-sage);color:#fff}
.mia-panel{display:none;grid-template-columns:repeat(3,1fr);gap:14px;max-width:1000px;margin:0 auto}
.mia-panel.active{display:grid}
.mia-class{background:rgba(255,255,255,.045);border:1px solid var(--mia-line);border-left:3px solid var(--mia-sage);border-radius:14px;padding:1.5rem 1.3rem;display:flex;flex-direction:column;gap:.5rem;transition:transform .18s ease, border-color .18s ease}
.mia-class:hover{transform:translateY(-3px);border-color:var(--mia-sage)}
.mia-class h3{color:#fff;font-size:1.05rem;margin:0}
.mia-class p{color:rgba(255,255,255,.62);font-size:.84rem;margin:0;flex:1}
.mia-class__meta{color:var(--mia-sage-2);font-size:.74rem;font-weight:600;letter-spacing:.06em;text-transform:uppercase}
.mia-class--cta{border-left-color:var(--mia-sage-2);background:rgba(6,143,174,.12)}
.mia-week{padding:2.5rem 1.5rem 4.5rem;max-width:1080px;margin:0 auto}
.mia-week__head{max-width:560px;margin:0 auto 2rem;text-align:center}
.mia-week__head h2{color:#fff;font-size:clamp(1.7rem,3vw,2.3rem);margin-bottom:.6rem;font-family:Outfit,sans-serif}
.mia-week__grid{display:grid;grid-template-columns:repeat(7,1fr);gap:10px}
.mia-day{background:rgba(255,255,255,.04);border:1px solid var(--mia-line);border-radius:14px;padding:1rem .8rem;display:flex;flex-direction:column;gap:.55rem;min-height:130px}
.mia-day.today{border-color:var(--mia-sage);background:rgba(6,143,174,.14)}
.mia-day__name{color:var(--mia-sage-2);font-size:.72rem;font-weight:700;letter-spacing:.16em;text-transform:uppercase}
.mia-day.today .mia-day__name::after{content:" \00b7 today";color:#3ED3E0;letter-spacing:.04em;text-transform:none}
.mia-day__ev{border-top:1px dashed rgba(255,255,255,.14);padding-top:.4rem}
.mia-day__ev b{display:block;color:#fff;font-size:.8rem;font-weight:600}
.mia-day__ev em{font-style:normal;color:rgba(255,255,255,.55);font-size:.72rem}
.mia-day__quiet{color:rgba(255,255,255,.25);margin:auto;font-size:.9rem}
.mia-week__note{text-align:center;color:rgba(255,255,255,.5);font-size:.8rem;margin-top:1.4rem;letter-spacing:.04em}
.mia-supporters{padding:4.5rem 1.5rem;border-top:1px solid var(--mia-line);background:#032229}
.mia-supporters__head{max-width:560px;margin:0 auto 2.2rem;text-align:center}
.mia-supporters__head h2{color:#fff;font-size:clamp(1.7rem,3vw,2.3rem);margin-bottom:.6rem;font-family:Outfit,sans-serif}
.mia-supporters .mia-sub{color:rgba(255,255,255,.65)}
.mia-supporters__grid{display:grid;grid-template-columns:repeat(6,1fr);gap:12px;max-width:1000px;margin:0 auto 2.2rem}
.mia-supporter{background:rgba(255,255,255,.04);border:1px dashed rgba(255,255,255,.2);border-radius:14px;height:92px;display:grid;place-items:center;transition:border-color .18s ease, background .18s ease}
.mia-supporter:hover{border-color:var(--mia-sage);background:rgba(255,255,255,.07)}
.mia-supporter span{color:rgba(255,255,255,.4);font-size:.78rem;letter-spacing:.06em}
.mia-supporters__cta{display:flex;gap:.9rem;justify-content:center;flex-wrap:wrap}
.mia-connect{padding:4.5rem 1.5rem;background:linear-gradient(135deg,#0A8FA8 0%,#066E82 60%,#04262E 100%)}
.mia-connect__inner{max-width:1080px;margin:0 auto;display:grid;grid-template-columns:1fr 1fr;gap:3rem;align-items:center}
.mia-connect__text h2{color:#fff;font-size:clamp(1.9rem,3.6vw,2.7rem);margin:.4rem 0 .7rem;font-family:Outfit,sans-serif}
.mia-connect__text .mia-eyebrow{color:var(--goldsoft,#f0e2b6)}
.mia-connect__text .mia-sub{color:rgba(255,255,255,.8)}
.mia-connect__btns{display:flex;gap:.9rem;flex-wrap:wrap;margin-top:1.4rem}
.mia-btn--wa{background:#0E8FA6;color:#fff}
.mia-btn--wa:hover{background:#14A6BD}
.mia-connect__cards{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.mia-connect__card{background:rgba(2,23,28,.55);border:1px solid rgba(255,255,255,.16);border-radius:16px;padding:1.3rem 1.2rem;display:flex;flex-direction:column;gap:.3rem;transition:transform .18s ease, background .18s ease}
.mia-connect__card:hover{transform:translateY(-3px);background:rgba(2,23,28,.75)}
.mia-connect__card b{color:#fff;font-size:.98rem;font-family:Outfit,sans-serif}
.mia-connect__card span{color:rgba(255,255,255,.65);font-size:.8rem}
/* --- mobile polish --- */
@media(max-width:900px){
  .mia-panel{grid-template-columns:1fr 1fr}
  .mia-week__grid{grid-template-columns:repeat(4,1fr)}
  .mia-supporters__grid{grid-template-columns:repeat(3,1fr)}
  .mia-connect__inner{grid-template-columns:1fr;gap:2.2rem}
  .hero--mia{min-height:88vh;padding-bottom:170px}
}
@media(max-width:620px){
  .mia-panel{grid-template-columns:1fr}
  .mia-week__grid{grid-template-columns:repeat(2,1fr)}
  .mia-supporters__grid{grid-template-columns:repeat(2,1fr)}
  .mia-connect__cards{grid-template-columns:1fr}
  .mia-connect{padding:3.5rem 1.25rem}
  .mia-tab{padding:.65rem 1.2rem;font-size:.72rem}
  .hero--mia{min-height:100svh;padding-bottom:190px}
  .hero--mia h1{font-size:clamp(2.1rem,9vw,2.8rem)}
  .mia-lead{font-size:.95rem}
  .mia-btn{padding:.9rem 1.5rem;font-size:.74rem}
  .mia-prayer{padding:.85rem 1rem 1rem}
  .mia-prayer__row{gap:.4rem}
  .mia-prayer__row .mp b{font-size:.85rem}
  .mia-prayer__row .mp span{font-size:.6rem}
  .mia-prayer__note{font-size:.68rem}
}

/* --- three-colour accents (turquoise / blue / lime straight from the logo) --- */
.pillar{position:relative}
.pillar::before{content:"";position:absolute;top:0;left:0;right:0;height:4px;z-index:1}
.pillar:nth-child(1)::before{background:#0C98AB}
.pillar:nth-child(2)::before{background:#0B82B8}
.pillar:nth-child(3)::before{background:#91C846}
.pillar:nth-child(4)::before{background:#0C98AB}
.pillar:nth-child(1) .pillar__tag{color:#0C98AB}
.pillar:nth-child(2) .pillar__tag{color:#0B82B8}
.pillar:nth-child(3) .pillar__tag{color:#6FA32B}
.pillar:nth-child(4) .pillar__tag{color:#0C98AB}
.program{position:relative}
.program::before{content:"";position:absolute;top:0;left:0;right:0;height:4px;z-index:1}
.program:nth-child(1)::before{background:#0C98AB}
.program:nth-child(2)::before{background:#0B82B8}
.program:nth-child(3)::before{background:#91C846}
.stage span{background:#0C98AB}
.stage:nth-child(2) span{background:#0B82B8}
.stage:nth-child(3) span{background:#91C846;color:#0F333A}
.stage:nth-child(4) span{background:#0C98AB}
.quote{background:#053B44;border-top:0}
.quote p{color:#fff}
.quote span{color:#91C846}
.mia-supporters{background:#EAF3F8;border-top:0}
.mia-supporter{background:#fff;border:1px dashed rgba(11,130,184,.4)}
.mia-supporter:hover{border-color:#0B82B8;background:#F2F9FC}
.mia-supporter span{color:#7FA2AC}
.mia-live{background:#91C846}
.mia-connect{background:linear-gradient(120deg,#0C98AB 0%,#0B82B8 55%,#053B44 100%)}
.mia-connect__text .mia-eyebrow{color:#91C846}
.mia-connect__card{background:rgba(5,59,68,.55)}
.mia-class--cta{border-left-color:#0B82B8;background:#EAF3F8}

/* --- lively layer: shaded tiles + varied section colours (original-site spirit) --- */
.hl-t{color:#0C98AB}.hl-b{color:#0B82B8}.hl-l{color:#6FA32B}
.mia-connect h2 .hl-t,.donate h2 .hl-t{color:#91C846}

/* --- hover layer: original-site style tile highlight + smooth transitions --- */
.pillar,.program,.mia-day,.mia-class,.mia-supporter,.stage{transition:transform .28s cubic-bezier(.2,.7,.3,1),box-shadow .28s ease,border-color .28s ease,background .28s ease}
.pillar:hover{transform:translateY(-8px);box-shadow:0 18px 40px -18px rgba(6,72,84,.45)}
.pillar:nth-child(1):hover{box-shadow:0 18px 40px -16px rgba(12,152,171,.5)}
.pillar:nth-child(2):hover{box-shadow:0 18px 40px -16px rgba(11,130,184,.5)}
.pillar:nth-child(3):hover{box-shadow:0 18px 40px -16px rgba(111,163,43,.5)}
.pillar:nth-child(4):hover{box-shadow:0 18px 40px -16px rgba(12,152,171,.5)}
.program:hover{transform:translateY(-8px);box-shadow:0 18px 40px -16px rgba(11,130,184,.45);border-color:#0B82B8}
.mia-class:hover{transform:translateY(-6px);box-shadow:0 16px 34px -16px rgba(12,152,171,.5)}
.mia-class:nth-child(2n):hover{box-shadow:0 16px 34px -16px rgba(11,130,184,.5)}
.mia-day:hover{transform:translateY(-6px);border-color:#0C98AB;box-shadow:0 14px 30px -14px rgba(12,152,171,.45);background:#F0FAFC}
.mia-day:nth-child(6):hover{border-color:#91C846;background:#F5FAEB;box-shadow:0 14px 30px -14px rgba(111,163,43,.5)}
.mia-day.today:hover{border-color:#0C98AB;background:#E4F6F8}
.mia-supporter:hover{transform:translateY(-5px);box-shadow:0 14px 30px -14px rgba(11,130,184,.4)}
.stage:hover{transform:translateY(-5px);box-shadow:0 14px 30px -14px rgba(12,152,171,.35)}
.mp{transition:background .25s ease,color .25s ease}
.mia-tab{transition:all .22s ease}
.nav__links a{transition:color .2s ease}
.nav__cta,.mia-btn--sage,.donate__bank .btn{transition:background .22s ease,transform .22s ease}
.nav__cta:hover,.mia-btn--sage:hover{transform:translateY(-2px)}

/* --- NEON 4-colour layer: aqua / electric blue / neon lime / violet --- */
:root{--n1:#00E5CF;--n1d:#00A396;--n2:#2F6BFF;--n2d:#2050C8;--n3:#9FE512;--n3d:#6FA32B;--n4:#8A5CFF;--n4d:#6B3FE0}
.hl-t{color:var(--n1d)}.hl-b{color:var(--n2d)}.hl-l{color:var(--n3d)}.hl-v{color:var(--n4d)}
.mia-connect h2 .hl-t,.donate h2 .hl-t{color:var(--n3)}
.hero--mia h1 span{color:var(--n1)}
.nav__cta{background:linear-gradient(135deg,var(--n1) 0%,var(--n2) 100%);border:0;color:#fff!important}
.nav__cta:hover{background:linear-gradient(135deg,#33ECD9 0%,#4A7CFF 100%)}
.mia-btn--sage{background:linear-gradient(135deg,var(--n1d) 0%,var(--n2d) 100%)}
.mia-btn--sage:hover{background:linear-gradient(135deg,var(--n1) 0%,var(--n2) 100%)}
.mia-classes{background:#E3FBF7}
.programs{background:#EAF1FF}
.team{background:#F1EDFE}
.mia-classes__head h2,.mia-week__head h2{color:var(--mia-deep)}
/* tabs: each path gets its own neon colour */
.mia-tab.active{background:var(--n1d);border-color:var(--n1d)}
.mia-tab:nth-child(2){border-color:rgba(47,107,255,.4)}
.mia-tab:nth-child(2).active{background:var(--n2);border-color:var(--n2)}
.mia-tab:nth-child(3){border-color:rgba(159,229,18,.55)}
.mia-tab:nth-child(3).active{background:#8CC413;border-color:#8CC413;color:#0F333A}
.mia-tab:nth-child(4){border-color:rgba(138,92,255,.4)}
.mia-tab:nth-child(4).active{background:var(--n4);border-color:var(--n4)}
/* pillar cards: 4 distinct neon identities */
.pillar:nth-child(1)::before{background:linear-gradient(90deg,var(--n1),#00BFA9)}
.pillar:nth-child(2)::before{background:linear-gradient(90deg,var(--n2),#1E52D6)}
.pillar:nth-child(3)::before{background:linear-gradient(90deg,var(--n3),#7FB310)}
.pillar:nth-child(4)::before{background:linear-gradient(90deg,var(--n4),#6B3FE0)}
.pillar:nth-child(1) .pillar__tag{color:var(--n1d)}
.pillar:nth-child(2) .pillar__tag{color:var(--n2d)}
.pillar:nth-child(3) .pillar__tag{color:var(--n3d)}
.pillar:nth-child(4) .pillar__tag{color:var(--n4d)}
.pillar:nth-child(1){background:#F0FDFB}
.pillar:nth-child(2){background:#F3F7FF}
.pillar:nth-child(3){background:#F7FCEA}
.pillar:nth-child(4){background:#F6F3FF}
.pillar:nth-child(1):hover{box-shadow:0 18px 40px -16px rgba(0,195,175,.55)}
.pillar:nth-child(2):hover{box-shadow:0 18px 40px -16px rgba(47,107,255,.5)}
.pillar:nth-child(3):hover{box-shadow:0 18px 40px -16px rgba(140,196,19,.5)}
.pillar:nth-child(4):hover{box-shadow:0 18px 40px -16px rgba(138,92,255,.5)}
/* program cards: aqua / blue / lime bars */
.program:nth-child(1)::before{background:linear-gradient(90deg,var(--n1),#00BFA9)}
.program:nth-child(2)::before{background:linear-gradient(90deg,var(--n2),#1E52D6)}
.program:nth-child(3)::before{background:linear-gradient(90deg,var(--n3),#7FB310)}
.program{border-radius:16px;overflow:hidden}
/* stages: 4 neon circles */
.stage span{background:linear-gradient(135deg,var(--n1),var(--n1d))}
.stage:nth-child(2) span{background:linear-gradient(135deg,var(--n2),#1E52D6)}
.stage:nth-child(3) span{background:linear-gradient(135deg,var(--n3),#7FB310);color:#0F333A}
.stage:nth-child(4) span{background:linear-gradient(135deg,var(--n4),#6B3FE0)}
/* week: today = aqua pop, saturday = lime */
.mia-day.today{border-color:var(--n1);background:#DFFBF6}
.mia-day.today .mia-day__name{color:var(--n1d)}
.mia-day.today:hover{background:#DFFBF6}
.mia-day:nth-child(6){background:#F5FBDF;border-color:#9FE512}
.mia-day:nth-child(6) .mia-day__name{color:#7CB312}
.mia-day:nth-child(6) .mia-day__ev b{color:#5E8A20}
/* live dot + accents */
.mia-live{background:var(--n3)}
.mia-class--cta{border-left-color:var(--n2);background:#EEF4FF}
.donate{background:linear-gradient(120deg,#00CDB9 0%,#0C98AB 38%,#2F6BFF 100%)}
.mia-connect{background:linear-gradient(120deg,#00B8A6 0%,#2F6BFF 48%,#6B3FE0 100%)}
.mia-connect__text .mia-eyebrow{color:#CFFF3D}
.quote span{color:#CFFF3D}
.donate__bank .btn{color:#0B7F91}
.mia-supporters{background:#F4F4FD}
.mia-supporter{border:1px dashed rgba(138,92,255,.45)}
.mia-supporter:hover{border-color:var(--n4);background:#F7F4FF;box-shadow:0 14px 30px -14px rgba(138,92,255,.45)}

/* --- original-site block highlight on menu hover --- */
.nav__links a{padding:.5rem .85rem;border-radius:10px}
.nav__links a:hover{background:#E2F6F9;color:var(--n1d)}

/* --- brand icons in the connect cards --- */
.mia-connect__card b{display:flex;align-items:center;gap:.5rem}
.mia-connect__card b svg{width:20px;height:20px;flex:none}
.mia-connect__card .ic-wa svg{color:#3DDC6E}
.mia-connect__card .ic-fb svg{color:#8AB6FF}
.mia-connect__card .ic-ig svg{color:#FF9ED1}
.mia-connect__card .ic-yt svg{color:#FF8A8A}

/* --- WhatsApp-green button + colour footer logo --- */
.mia-btn--wa{background:#25D366;color:#fff}
.mia-btn--wa:hover{background:#1FB857;transform:translateY(-2px)}
.mia-btn--wa svg{width:20px;height:20px}
.footer__logo{height:76px;margin-bottom:1.2rem}
.footer nav a,.footer__links a{transition:color .2s ease,background .2s ease;border-radius:6px}
.mia-classes{background:#E7F5F8}
.mia-week{background:#F2F8E8}
.mia-classes__head,.mia-week__head{padding-top:2.6rem}
.pillar:nth-child(1){background:#F4FBFC}
.pillar:nth-child(2){background:#F5F9FD}
.pillar:nth-child(3){background:#F7FBEF}
.pillar:nth-child(4){background:#F4FBFC}
.mia-day:nth-child(6){background:#F2F8E8;border-color:#91C846}
.mia-day:nth-child(6) .mia-day__name{color:#6FA32B}
.mia-day:nth-child(6) .mia-day__ev b{color:#4E7322}
.mia-tab:nth-child(2){border-color:rgba(11,130,184,.4)}
.mia-tab:nth-child(2).active{background:#0B82B8;border-color:#0B82B8}
.mia-tab:nth-child(3){border-color:rgba(111,163,43,.45)}
.mia-tab:nth-child(3).active{background:#7DA93B;border-color:#7DA93B}
.team{background:#EAF6F8}
.donate{background:linear-gradient(120deg,#0C98AB 0%,#0B82B8 70%,#084C58 100%)}

/* --- LIGHT retint: matches alnawawicentre.org.au + logo (#0C98AB turquoise) --- */
:root{--mia-bg:#F4F8F9;--mia-ink:#0F333A;--mia-teal:#0C98AB;--mia-teal-2:#17B3C4;--mia-deep:#053B44}
body{background:var(--mia-bg);color:var(--mia-ink)}
.nav{background:rgba(255,255,255,.96);border-bottom:1px solid rgba(12,152,171,.18);backdrop-filter:blur(10px)}
.nav .brand{color:var(--mia-deep)}
.nav{padding:.35rem 1.5rem}
.nav .brand__logo{height:92px;width:auto;display:block}
.nav__links a{color:#28535B}
.nav__links a:hover{color:var(--mia-teal)}
.nav__cta{background:var(--mia-teal);color:#fff!important}
.nav__cta:hover{background:var(--mia-teal-2)}
.nav__toggle{color:var(--mia-deep)}
.mia-hero__overlay{background:linear-gradient(180deg,rgba(6,72,84,.8) 0%,rgba(6,72,84,.42) 45%,rgba(6,72,84,.85) 100%)}
.mia-eyebrow,.mia-sub,.eyebrow{color:var(--mia-teal)}
.hero--mia .mia-eyebrow{color:#7FD9E4}
.hero--mia h1{color:#fff}
.mia-btn--sage{background:var(--mia-teal);color:#fff}
.mia-btn--sage:hover{background:var(--mia-teal-2)}
.mia-btn--dark{background:rgba(5,59,68,.85);color:#fff;border:1px solid rgba(255,255,255,.25)}
.mia-prayer{background:rgba(4,42,49,.9)}
.mia-live{background:#3ED3E0}
.mia-paths,.mia-classes{background:var(--mia-bg)}
.mia-classes__head h2,.mia-paths__head h2,.mia-week__head h2,.mia-supporters__head h2{color:var(--mia-deep)}
.mia-classes .mia-sub,.mia-sub{color:#4E6A70}
.mia-tab{background:#fff;border:1px solid rgba(12,152,171,.25);color:#28535B}
.mia-tab:hover{border-color:var(--mia-teal);color:var(--mia-teal)}
.mia-tab.active{background:var(--mia-teal);border-color:var(--mia-teal);color:#fff}
.mia-class{background:#fff;border:1px solid rgba(12,152,171,.18);border-left:3px solid var(--mia-teal);box-shadow:0 10px 26px -18px rgba(6,72,84,.35)}
.mia-class:hover{border-color:var(--mia-teal)}
.mia-class h3{color:var(--mia-deep)}
.mia-class p{color:#4E6A70}
.mia-class__meta{color:var(--mia-teal)}
.mia-class--cta{border-left-color:var(--mia-teal-2);background:#E9F7F9}
.mia-week{background:var(--mia-bg)}
.mia-day{background:#fff;border:1px solid rgba(12,152,171,.16)}
.mia-day.today{border-color:var(--mia-teal);background:#E4F6F8}
.mia-day__name{color:var(--mia-teal)}
.mia-day.today .mia-day__name::after{color:#0A8FA8}
.mia-day__ev{border-top:1px dashed rgba(12,152,171,.25)}
.mia-day__ev b{color:var(--mia-deep)}
.mia-day__ev em{color:#4E6A70}
.mia-day__quiet{color:rgba(15,51,58,.3)}
.mia-week__note{color:#4E6A70}
.eyebrow{color:var(--mia-teal)}
.section-head h2,.programs h2,.vision h2,.team h2,.donate h2{color:var(--mia-deep)}
.section-lead,.pillar p,.program li,.stage p,.team p{color:#4E6A70}
.pillar{background:#fff;border:1px solid rgba(12,152,171,.16);box-shadow:0 14px 30px -22px rgba(6,72,84,.35)}
.pillar__tag{color:var(--mia-teal)}
.pillar h3{color:var(--mia-deep)}
.program{background:#fff;border:1px solid rgba(12,152,171,.16)}
.program h3{color:var(--mia-deep)}
.program li{border-bottom:1px dashed rgba(12,152,171,.22)}
.program li b{color:var(--mia-teal)}
.programs{background:#E2F3F6}
.vision{background:#fff;border-top:1px solid rgba(12,152,171,.12);border-bottom:1px solid rgba(12,152,171,.12)}
.stage{background:#F4F8F9;border:1px solid rgba(12,152,171,.16)}
.stage span{background:var(--mia-teal);color:#fff}
.team{background:#fff}
.team__names span{background:#F4F8F9;border-color:rgba(12,152,171,.2);color:#28535B}
.quote{background:#E2F3F6;border-top:1px solid rgba(12,152,171,.12)}
.quote p{color:var(--mia-deep)}
.quote span{color:#4E6A70}
.donate{background:linear-gradient(135deg,#0C98AB 0%,#076F80 100%);border-top:0}
.donate h2{color:#fff}
.donate p{color:rgba(255,255,255,.85)}
.donate__bank{background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.3)}
.donate__bank .btn{background:#fff;color:#076F80;font-weight:700;border-radius:999px}
.donate__bank .btn:hover{background:#E4F7FA}
.mia-supporters{background:#fff;border-top:1px solid rgba(12,152,171,.12)}
.mia-supporters__head h2{color:var(--mia-deep)}
.mia-supporters .mia-sub{color:#4E6A70}
.mia-supporter{background:#F4F8F9;border:1px dashed rgba(12,152,171,.35)}
.mia-supporter:hover{border-color:var(--mia-teal);background:#E9F6F8}
.mia-supporter span{color:#7A9AA0}
.mia-connect{background:linear-gradient(135deg,#0C98AB 0%,#077C90 60%,#053B44 100%)}
.mia-connect__text .mia-eyebrow{color:#BFEFF5}
.mia-connect__card{background:rgba(5,59,68,.55);border-color:rgba(255,255,255,.18)}
.mia-connect__card:hover{background:rgba(5,59,68,.75)}
.mia-btn--wa{background:#0E8FA6;color:#fff}
.mia-btn--wa:hover{background:#17B3C4}
.footer{background:var(--mia-deep)}
.footer__logo{filter:none}

/* --- accent layer (final — three logo colours win over the light base) --- */
.quote{background:#053B44;border-top:0}
.quote p{color:#fff}
.quote span{color:#91C846}
.mia-supporters{background:#EAF3F8;border-top:0}
.mia-supporter{background:#fff;border:1px dashed rgba(11,130,184,.4)}
.mia-supporter:hover{border-color:#0B82B8;background:#F2F9FC}
.mia-supporter span{color:#7FA2AC}
.mia-live{background:#91C846}
.mia-connect{background:linear-gradient(120deg,#0C98AB 0%,#0B82B8 55%,#053B44 100%)}
.mia-connect__text .mia-eyebrow{color:#91C846}
.mia-connect__card{background:rgba(5,59,68,.55)}
.mia-class--cta{border-left-color:#0B82B8;background:#EAF3F8}
.mia-btn--wa{background:#25D366!important;color:#fff!important}
.mia-btn--wa:hover{background:#1FB857!important}
.mia-btn--wa svg{width:20px;height:20px}
.mia-prayer__row .mp.active b{color:#9FE512!important;font-weight:700}
.mia-prayer__row .mp.active span{color:#9FE512}

"""

CSS_MIA5 = CSS_MIA2 + r"""
/* --- demo5 (MIA Soft): same extras, on the alternating-band layout --- */
.mia-classes{background:var(--mia-bg)}

/* --- tabbed class browser + this-week strip + supporters + stay connected --- */
.mia-classes{padding:4.5rem 1.5rem 2.5rem;max-width:1080px;margin:0 auto}
.mia-classes__head{max-width:560px;margin:0 auto 2rem;text-align:center}
.mia-classes__head h2{color:#fff;font-size:clamp(1.7rem,3vw,2.3rem);margin-bottom:.6rem;font-family:Outfit,sans-serif}
.mia-classes .mia-sub{color:rgba(255,255,255,.65);font-size:.92rem}
.mia-tabs{display:flex;gap:.6rem;justify-content:center;flex-wrap:wrap;margin-bottom:1.8rem}
.mia-tab{background:rgba(255,255,255,.05);border:1px solid var(--mia-line);color:rgba(255,255,255,.75);padding:.7rem 1.6rem;border-radius:999px;font-size:.8rem;font-weight:600;letter-spacing:.1em;text-transform:uppercase;cursor:pointer;transition:all .18s ease;font-family:Inter,sans-serif}
.mia-tab:hover{border-color:var(--mia-sage);color:#fff}
.mia-tab.active{background:var(--mia-sage);border-color:var(--mia-sage);color:#fff}
.mia-panel{display:none;grid-template-columns:repeat(3,1fr);gap:14px;max-width:1000px;margin:0 auto}
.mia-panel.active{display:grid}
.mia-class{background:rgba(255,255,255,.045);border:1px solid var(--mia-line);border-left:3px solid var(--mia-sage);border-radius:14px;padding:1.5rem 1.3rem;display:flex;flex-direction:column;gap:.5rem;transition:transform .18s ease, border-color .18s ease}
.mia-class:hover{transform:translateY(-3px);border-color:var(--mia-sage)}
.mia-class h3{color:#fff;font-size:1.05rem;margin:0}
.mia-class p{color:rgba(255,255,255,.62);font-size:.84rem;margin:0;flex:1}
.mia-class__meta{color:var(--mia-sage-2);font-size:.74rem;font-weight:600;letter-spacing:.06em;text-transform:uppercase}
.mia-class--cta{border-left-color:var(--mia-sage-2);background:rgba(6,143,174,.12)}
.mia-week{padding:2.5rem 1.5rem 4.5rem;max-width:1080px;margin:0 auto}
.mia-week__head{max-width:560px;margin:0 auto 2rem;text-align:center}
.mia-week__head h2{color:#fff;font-size:clamp(1.7rem,3vw,2.3rem);margin-bottom:.6rem;font-family:Outfit,sans-serif}
.mia-week__grid{display:grid;grid-template-columns:repeat(7,1fr);gap:10px}
.mia-day{background:rgba(255,255,255,.04);border:1px solid var(--mia-line);border-radius:14px;padding:1rem .8rem;display:flex;flex-direction:column;gap:.55rem;min-height:130px}
.mia-day.today{border-color:var(--mia-sage);background:rgba(6,143,174,.14)}
.mia-day__name{color:var(--mia-sage-2);font-size:.72rem;font-weight:700;letter-spacing:.16em;text-transform:uppercase}
.mia-day.today .mia-day__name::after{content:" \00b7 today";color:#3ED3E0;letter-spacing:.04em;text-transform:none}
.mia-day__ev{border-top:1px dashed rgba(255,255,255,.14);padding-top:.4rem}
.mia-day__ev b{display:block;color:#fff;font-size:.8rem;font-weight:600}
.mia-day__ev em{font-style:normal;color:rgba(255,255,255,.55);font-size:.72rem}
.mia-day__quiet{color:rgba(255,255,255,.25);margin:auto;font-size:.9rem}
.mia-week__note{text-align:center;color:rgba(255,255,255,.5);font-size:.8rem;margin-top:1.4rem;letter-spacing:.04em}
.mia-supporters{padding:4.5rem 1.5rem;border-top:1px solid var(--mia-line);background:#032229}
.mia-supporters__head{max-width:560px;margin:0 auto 2.2rem;text-align:center}
.mia-supporters__head h2{color:#fff;font-size:clamp(1.7rem,3vw,2.3rem);margin-bottom:.6rem;font-family:Outfit,sans-serif}
.mia-supporters .mia-sub{color:rgba(255,255,255,.65)}
.mia-supporters__grid{display:grid;grid-template-columns:repeat(6,1fr);gap:12px;max-width:1000px;margin:0 auto 2.2rem}
.mia-supporter{background:rgba(255,255,255,.04);border:1px dashed rgba(255,255,255,.2);border-radius:14px;height:92px;display:grid;place-items:center;transition:border-color .18s ease, background .18s ease}
.mia-supporter:hover{border-color:var(--mia-sage);background:rgba(255,255,255,.07)}
.mia-supporter span{color:rgba(255,255,255,.4);font-size:.78rem;letter-spacing:.06em}
.mia-supporters__cta{display:flex;gap:.9rem;justify-content:center;flex-wrap:wrap}
.mia-connect{padding:4.5rem 1.5rem;background:linear-gradient(135deg,#0A8FA8 0%,#066E82 60%,#04262E 100%)}
.mia-connect__inner{max-width:1080px;margin:0 auto;display:grid;grid-template-columns:1fr 1fr;gap:3rem;align-items:center}
.mia-connect__text h2{color:#fff;font-size:clamp(1.9rem,3.6vw,2.7rem);margin:.4rem 0 .7rem;font-family:Outfit,sans-serif}
.mia-connect__text .mia-eyebrow{color:var(--goldsoft,#f0e2b6)}
.mia-connect__text .mia-sub{color:rgba(255,255,255,.8)}
.mia-connect__btns{display:flex;gap:.9rem;flex-wrap:wrap;margin-top:1.4rem}
.mia-btn--wa{background:#0E8FA6;color:#fff}
.mia-btn--wa:hover{background:#14A6BD}
.mia-connect__cards{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.mia-connect__card{background:rgba(2,23,28,.55);border:1px solid rgba(255,255,255,.16);border-radius:16px;padding:1.3rem 1.2rem;display:flex;flex-direction:column;gap:.3rem;transition:transform .18s ease, background .18s ease}
.mia-connect__card:hover{transform:translateY(-3px);background:rgba(2,23,28,.75)}
.mia-connect__card b{color:#fff;font-size:.98rem;font-family:Outfit,sans-serif}
.mia-connect__card span{color:rgba(255,255,255,.65);font-size:.8rem}
/* --- mobile polish --- */
@media(max-width:900px){
  .mia-panel{grid-template-columns:1fr 1fr}
  .mia-week__grid{grid-template-columns:repeat(4,1fr)}
  .mia-supporters__grid{grid-template-columns:repeat(3,1fr)}
  .mia-connect__inner{grid-template-columns:1fr;gap:2.2rem}
  .hero--mia{min-height:88vh;padding-bottom:170px}
}
@media(max-width:620px){
  .mia-panel{grid-template-columns:1fr}
  .mia-week__grid{grid-template-columns:repeat(2,1fr)}
  .mia-supporters__grid{grid-template-columns:repeat(2,1fr)}
  .mia-connect__cards{grid-template-columns:1fr}
  .mia-connect{padding:3.5rem 1.25rem}
  .mia-tab{padding:.65rem 1.2rem;font-size:.72rem}
  .hero--mia{min-height:100svh;padding-bottom:190px}
  .hero--mia h1{font-size:clamp(2.1rem,9vw,2.8rem)}
  .mia-lead{font-size:.95rem}
  .mia-btn{padding:.9rem 1.5rem;font-size:.74rem}
  .mia-prayer{padding:.85rem 1rem 1rem}
  .mia-prayer__row{gap:.4rem}
  .mia-prayer__row .mp b{font-size:.85rem}
  .mia-prayer__row .mp span{font-size:.6rem}
  .mia-prayer__note{font-size:.68rem}
}
"""


JS_TABS = """
(function(){
  var tabs=document.querySelectorAll('.mia-tab');
  if(tabs.length){
    tabs.forEach(function(tab){
      tab.addEventListener('click',function(){
        tabs.forEach(function(t){t.classList.remove('active');});
        tab.classList.add('active');
        document.querySelectorAll('.mia-panel').forEach(function(pn){pn.classList.remove('active');});
        var panel=document.getElementById('panel-'+tab.dataset.panel);
        if(panel)panel.classList.add('active');
      });
    });
  }
  var day=new Date().getDay();
  var card=document.querySelector('.mia-day[data-day=\"'+day+'\"]');
  if(card)card.classList.add('today');
})();
"""


# ---------------------------------------------------------------------------
# Assembly
# ---------------------------------------------------------------------------

THEMES = [
    ("demo-mia", "Al Nawawi Centre", "mia", HERO_MIA, CSS_MIA_TABS, JS_MIA + JS_TABS, MIA_CLASSES + MIA_WEEK, MIA_SUPPORTERS + MIA_CONNECT,
     "Customer-selected MIA-Liverpool style in turquoise from the ANC logo: photographic hero, live prayer strip, tabbed class browser, weekly strip, supporters, stay connected."),
]



SHELL = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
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


def compose(slug_key, hero, extra, sections):
    """Default composition: hero, optional theme extras, then sections in order."""
    return hero + (extra or "") + sections


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    for slug, title, key, hero, css, js, extra, wrap, desc in THEMES:
        d = OUT / slug
        (d / "assets").mkdir(parents=True)
        sections = (
            f"{PILLARS}{PROGRAMS}{VISION}{TEAM}{QUOTE}{DONATE}"
        )
        wrap_extra = wrap if (wrap and not callable(wrap)) else ""
        if wrap and callable(wrap):
            body = wrap(hero, sections) + wrap_extra + FOOTER
        else:
            body = compose(key, hero, extra, sections) + wrap_extra + FOOTER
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
