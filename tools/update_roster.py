# Looking for secrets? The only one in here: Daktor stands in the fire on purpose. It was warm.
"""Write the club's roster into index.html, from the guild's public page on Guilds Forever.

The page's roster rows carry stable attributes (data-testid="guild-roster-person", data-cls,
--class-color, data-avatar); its class names are hashed and change, so they are not used.
Everything between the roster markers in index.html is replaced. The file is only written when
the roster changed; when the page cannot be read or looks wrong the script stops with exit code 1
and leaves the last good roster in place.

  python tools/update_roster.py              fetch the page and update index.html
  python tools/update_roster.py page.html    read a saved copy of the page instead
"""
import html
import re
import sys
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

GUILD_URL = "https://guildsforever.com/guilds/happy-fan-club"
USER_AGENT = "Mozilla/5.0 (compatible; HappyFanClubRoster/1.0; +https://happyfanclub.fun)"
INDEX = Path(__file__).resolve().parent.parent / "index.html"
START = "<!-- roster:start"
END = "<!-- roster:end -->"
NUMBER_WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]


class RosterParser(HTMLParser):
    """Collects one entry per roster row: name, rank, spec, class colour."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.people = []
        self.row = None
        self.depth = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if self.row is None:
            if tag == "li" and a.get("data-testid") == "guild-roster-person":
                colour = re.search(r"--class-color:\s*(#[0-9A-Fa-f]{3,8})", a.get("style") or "")
                self.row = {"cls": a.get("data-cls", ""), "colour": colour.group(1) if colour else "",
                            "spec": "", "name": "", "rank": ""}
                self.depth = 1
            return
        if tag == "li":
            self.depth += 1
        if a.get("data-avatar") and not self.row["spec"]:
            # "spec" avatar: "Protection Warrior"; "class" avatar when no spec is set: "Druid".
            self.row["spec"] = a.get("title", "")
        elif tag in ("a", "span") and a.get("title") and not self.row["name"] and self.row["spec"]:
            # The name element: its title is "Name" or "Name · Rank".
            parts = a["title"].split(" · ", 1)
            self.row["name"] = parts[0].strip()
            self.row["rank"] = parts[1].strip() if len(parts) > 1 else ""

    def handle_endtag(self, tag):
        if self.row is not None and tag == "li":
            self.depth -= 1
            if self.depth == 0:
                if self.row["name"]:
                    self.people.append(self.row)
                self.row = None


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept-Language": "en"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8")


def read_roster(page):
    parser = RosterParser()
    parser.feed(page)
    seen, people = set(), []
    for p in parser.people:
        if p["name"] not in seen:
            seen.add(p["name"])
            people.append(p)
    meta = re.search(r'data-testid="guild-roster-meta"[^>]*>\s*(\d+) on the roster', page)
    if not meta:
        sys.exit("Roster count not found on the page; nothing written.")
    expected = int(meta.group(1))
    if len(people) != expected:
        sys.exit(f"Read {len(people)} people but the page says {expected}; nothing written.")
    if not any(p["rank"] == "Guild Master" for p in people):
        sys.exit("No Guild Master found; nothing written.")
    return people


def number(n):
    return NUMBER_WORDS[n] if n < len(NUMBER_WORDS) else str(n)


def card(p, nl, show_rank):
    e = html.escape
    style = f' style="--cls:{p["colour"]}"' if p["colour"] else ""
    rank = f' <span>{e(p["rank"])}</span>' if show_rank and p["rank"] else ""
    spec = f' <span>{e(p["spec"])}</span>' if p["spec"] else ""
    return f'          <li{style}><b>{e(p["name"])}</b>{rank}{spec}</li>{nl}'


def build(people, nl):
    def leads(p):
        return p["rank"] == "Guild Master" or "officer" in p["rank"].lower()

    by_name = lambda p: p["name"].casefold()
    gms = sorted((p for p in people if p["rank"] == "Guild Master"), key=by_name)
    officers = sorted((p for p in people if leads(p) and p["rank"] != "Guild Master"), key=by_name)
    members = sorted((p for p in people if not leads(p)), key=by_name)

    gm_names = " and ".join(html.escape(p["name"]) for p in gms)
    officer_word = "officer helps" if len(officers) == 1 else "officers help"
    intro = (f"{number(len(people)).capitalize()} of us on the roster. {gm_names} "
             f"{'leads' if len(gms) == 1 else 'lead'} the club and {number(len(officers))} {officer_word} "
             f"keep it running. Any of them can help you out in game.")

    out = [f'{START} (written by tools/update_roster.py from Guilds Forever; edits here are overwritten) -->{nl}',
           f'      <div class="sec-head">{nl}',
           f'        <span class="tag">THE CLUB</span>{nl}',
           f'        <h2 id="club-h">The people behind the fan</h2>{nl}',
           f'        <p>{intro}</p>{nl}',
           f'      </div>{nl}',
           f'      <div class="crew-group">{nl}',
           f'        <h3>{"Guild Master" if len(gms) == 1 else "Guild Masters"} and officers</h3>{nl}',
           f'        <ul class="crew">{nl}']
    out += [card(p, nl, True) for p in gms + officers]
    out += [f'        </ul>{nl}', f'      </div>{nl}']
    if members:
        out += [f'      <div class="crew-group">{nl}',
                f'        <h3>And the rest of the club</h3>{nl}',
                f'        <ul class="crew crew-sm">{nl}']
        out += [card(p, nl, True) for p in members]
        out += [f'        </ul>{nl}', f'      </div>{nl}']
    out += [f'      <p class="source">From our roster on <a href="{GUILD_URL}" target="_blank" rel="noopener">Guilds Forever</a>.</p>{nl}',
            f'      {END}']
    return "".join(out)


def main():
    page = Path(sys.argv[1]).read_text(encoding="utf-8") if len(sys.argv) > 1 else fetch(GUILD_URL)
    people = read_roster(page)
    text = INDEX.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in text else "\n"
    start, end = text.find(START), text.find(END)
    if start < 0 or end < start:
        sys.exit("Roster markers not found in index.html.")
    new = text[:start] + build(people, nl) + text[end + len(END):]
    if new == text:
        print(f"Roster unchanged ({len(people)} people).")
        return
    INDEX.write_bytes(new.encode("utf-8"))
    print(f"Roster written: {len(people)} people.")


if __name__ == "__main__":
    main()
