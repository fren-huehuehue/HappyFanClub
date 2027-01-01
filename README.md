# Happy Fan Club Website

> Psst, you found the README. Yes, we know you can read this. No, there are no passwords in here. We checked, and then the fan checked. It just kept spinning.

Website for the Happy Fan Club, a gaming guild (est. 2016): World of Warcraft first, plus Hearthstone, Escape from Tarkov and more.

- Static site, no build: `index.html` is the homepage, `recruitment.html` the recruitment page, `tomuchsweat.html` the joke "raid logs" page (the logs link on the guild's profile points to https://happyfanclub.fun/tomuchsweat; not in the menu), `site.css` the styles of all pages; `logo.png` is the round crest at the top left, the big fan is inline SVG in each page; `favicon.svg` is the fan.
- The club section of `index.html` (`#club`) is written by `tools/update_roster.py` between the `roster:start` / `roster:end` markers, from the guild's public page on Guilds Forever (https://guildsforever.com/guilds/happy-fan-club): GM and officers, then the rest (who is an officer is the `OFFICERS` list in the script, not the rank in game), each with spec (or class) and a stripe in the class colour. Do not edit inside the markers. The GitHub Action `Roster` (`.github/workflows/roster.yml`) runs the script daily at 04:23 UTC and on demand (`gh workflow run roster.yml`); it commits only when the roster changed and then asks Pages to build, so `git pull` before working here. The script writes nothing when the page cannot be read or the count does not add up: that run fails and the site keeps its last roster. GitHub pauses scheduled runs after 60 days without activity in the repo; switch it back on under Actions.
- The three "Ask in game" contacts (with their Retail roles) are in the Join section of `index.html` and in `recruitment.html`, by hand.
- Recruitment needs change: update the classes, the text and the date in `recruitment.html` (also its band and description) and the RECRUITING line in the Join section of `index.html`.
- Look: the club's Discord icon and banners. Navy `#13294B`, cream `#FFF4D6`, coral `#FF6B6B`, yellow `#FFD23F`, teal `#5EEAD4`; Bungee for display, Noto Sans for text. Both fonts are served from `fonts/` (`@font-face` at the top of `site.css`, OFL licences next to them), not from Google.
- New Year dress, loaded by all pages, on Dutch time: `newyear.js` + `newyear.css` say "See you next year" with a clock until 1 January 2027 0:00 and "Happy New Year" with fireworks up to and including 5 January, each with a random line of banter (list in `newyear.js`), then the normal site. Check a day with `?day=2026-12-31`, `?day=2027-01-01` or `?day=2027-01-06` behind the address. Afterwards both files and their two lines in each page can go, or move the dates for a next year. The Christmas dress of 2026 (snow, lights, Santa hat) is `xmas.js` and `xmas.css` in commit 1cc73c6.
- Preview: open `index.html` in a browser.
- Live at https://happyfanclub.fun (GitHub Pages, `main` / root, `CNAME`); the tabard designer lives at `tabard.happyfanclub.fun`.

Fan content, not affiliated with or endorsed by Blizzard Entertainment.
