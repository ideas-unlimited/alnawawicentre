# Customer demo sites — theme selection

Five static single-page demos of the Al Nawawi Centre rebrand, each carrying the
real content (and real photography) from https://alnawawicentre.org.au/ so the
customer can choose a look in context rather than from mockups alone.

| Demo | URL | Look |
|------|-----|------|
| demo1-emerald-heritage | http://demo1.64.44.30.69.sslip.io/ | Calm cream + serif, deep-green hero with gold star pattern |
| demo2-grand-green | http://demo2.64.44.30.69.sslip.io/ | Full deep-green premium look, gold typography, arched photo |
| demo3-nur-beacon | http://demo3.64.44.30.69.sslip.io/ | Dark emerald night sky: animated glow, dome silhouette, typewriter headline, live next-prayer countdown |
| demo4-ornamental | http://demo4.64.44.30.69.sslip.io/ | Green header, prayer-times strip, arched imagery, ornamental gold |
| demo5-andalus | http://demo5.64.44.30.69.sslip.io/ | Golden-hour arcade: five arch windows with emerald-gold duotone photos, huge serif headline, green programs band, gold donate band |

All demos share the same sections (Our Centre pillars, 2026 programs, the four
project stages, Our Team, donation details) and differ only in styling/hero, so
comparing them is apples-to-apples. They are marked `noindex` and are throwaway
previews — the chosen direction is then implemented properly in the
`wordpress/wp-content/themes/alnawawi` block theme.

## Test locally

    cd demo-sites/out/demo1-emerald-heritage
    python -m http.server 8001     # then open http://localhost:8000/

(or simply open the demo's index.html directly in a browser — no server needed)

## Rebuild after tweaks

    cd demo-sites
    python build.py        # regenerates out/<demo>/ with self-contained assets

## Publish to the test VPS (only once finalized)

    tar czf /tmp/anc-demos.tgz -C out .
    scp /tmp/anc-demos.tgz adminuser@64.44.30.69:/tmp/
    scp infra/deploy-demos.sh adminuser@64.44.30.69:/tmp/
    ssh adminuser@64.44.30.69 "sudo mkdir -p /tmp/anc-demos && sudo tar xzf /tmp/anc-demos.tgz -C /tmp/anc-demos && sudo bash /tmp/deploy-demos.sh --with-https"

`deploy-demos.sh` is additive: it creates `/var/www/anc-demos/*` doc roots and a
single `/etc/nginx/sites-available/anc-demos.conf` include, and never touches
the main WordPress site config.

## Assets

`assets/` holds images downloaded from the live site (logo, mosque and community
photography, the Grand Mufti's photo). If the customer chooses a direction,
high-resolution originals should be requested from the Centre for the real site.
