# Looking for secrets? The only one in here: Daktor stands in the fire on purpose. It was warm.
"""Write the club's roster into index.html, from the guild's public page on Guilds Forever.

The page shows 16 people at a time, but its embedded data (the self.__next_f.push scripts) holds
the whole roster as a JSON list called "entries": name, class, spec, rank. That list is what is
read here; the number of members in the page description is the check that nobody is missing.
Everything between the roster markers in index.html is replaced. The file is only written when
the roster changed; when the page cannot be read or looks wrong the script stops with exit code 1
and leaves the last good roster in place.

  python tools/update_roster.py              fetch the page and update index.html
  python tools/update_roster.py page.html    read a saved copy of the page instead
"""
import difflib
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

GUILD_URL = "https://guildsforever.com/guilds/happy-fan-club"
USER_AGENT = "Mozilla/5.0 (compatible; HappyFanClubRoster/1.0; +https://happyfanclub.fun)"
INDEX = Path(__file__).resolve().parent.parent / "index.html"
START = "<!-- roster:start"
END = "<!-- roster:end -->"
# The officers on the site, by character name; the Officer rank in game is not used.
OFFICERS = {"Daktor Nightshade", "Skaði Æsgeir"}
NUMBER_WORDS = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]


CLASS_COLOURS = {
    "deathknight": "#C41E3A", "demonhunter": "#A330C9", "druid": "#FF7C0A", "evoker": "#33937F",
    "hunter": "#AAD372", "mage": "#3FC7EB", "monk": "#00FF98", "paladin": "#F48CBA", "priest": "#FFFFFF",
    "rogue": "#FFF468", "shaman": "#0070DD", "warlock": "#8788EE", "warrior": "#C69B6D",
}


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept-Language": "en"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8")


def page_data(page):
    """The page's embedded data: the string pieces of all self.__next_f.push([1, "..."]) calls."""
    pieces = re.findall(r'self\.__next_f\.push\(\[1,("(?:[^"\\]|\\.)*")\]\)', page)
    return "".join(json.loads(p) for p in pieces)


def roster_entries(data):
    """The "entries" list whose items are people (a name, a class and a rank)."""
    for m in re.finditer(r'"entries":(?=\[)', data):
        try:
            entries, _ = json.JSONDecoder().raw_decode(data, m.end())
        except ValueError:
            continue
        if entries and all(isinstance(e, dict) and {"name", "class", "rank"} <= e.keys() for e in entries):
            return entries
    sys.exit("Roster list not found in the page data; nothing written.")


def text_of(value):
    """A field as text; null and the page's "$undefined" count as empty."""
    return value.strip() if isinstance(value, str) and value != "$undefined" else ""


def person(entry):
    cls, spec = text_of(entry["class"]), text_of(entry.get("spec"))
    name, rank = text_of(entry["name"]), text_of(entry["rank"])
    if name in OFFICERS:
        rank = "Officer"
    elif "officer" in rank.lower():
        rank = "Member"
    # "feral_cat" is a spec with a variant: "Feral (Cat)". The plain "Member" rank says nothing, so it is left out.
    spec = re.sub(r"_(.+)", r" (\1)", spec)
    return {"name": name, "rank": "" if rank == "Member" else rank,
            "spec": f"{spec} {cls}".replace("-", " ").strip().title(),
            "colour": CLASS_COLOURS.get(cls.replace("-", ""), "")}


def typed_twice(entry, entries):
    """Typed by hand on Guilds Forever while the game has the same class under (almost) the same name: a leftover with a typo."""
    return entry.get("origin") == "hand" and any(
        e.get("origin") == "game" and e["class"] == entry["class"]
        and difflib.SequenceMatcher(None, text_of(e["name"]).casefold(), text_of(entry["name"]).casefold()).ratio() > .9
        for e in entries)


def read_roster(page):
    entries = roster_entries(page_data(page))
    doubles = {text_of(e["name"]) for e in entries if typed_twice(e, entries)}
    seen, people = set(), []
    for p in map(person, entries):
        if p["name"] and p["name"] not in seen:
            seen.add(p["name"])
            people.append(p)
    shown = re.search(r"\bMembers: (\d+)", page)  # in the page description; the big number on the page counts all characters in game
    if not shown:
        sys.exit("Roster count not found on the page; nothing written.")
    expected = int(shown.group(1))
    if len(people) != expected:
        sys.exit(f"Read {len(people)} people but the page says {expected}; nothing written.")
    if not any(p["rank"] == "Guild Master" for p in people):
        sys.exit("No Guild Master found; nothing written.")
    return [p for p in people if p["name"] not in doubles]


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
    intro = (f"{number(len(people)).capitalize()} characters on the roster, alts included. {gm_names} "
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
