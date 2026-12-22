# Translation brief: Polish -> English for dwadziesciajeden.pl

Site: "Dwadzieścia Jeden" ("Twenty-One"), the Polish Bitcoin Only community, part of the international TwentyOne network.
Audience of the English version: a curious person who found Bitcoin, may live in or visit Poland, wants to understand
what is going on, whom to meet, what to do. Not investors. Education, not advice.

## Tone
Plain, warm, direct. Short sentences. Like a friendly local explaining things over coffee. No hype, no marketing words,
no filler. Do not add facts that are not in the Polish source. Do not drop facts either. Never use em dashes (—);
use a colon, comma, full stop or parentheses instead. Use the Oxford-free British/neutral style, "organise" or "organize"
either is fine but be consistent: use American spelling.

## What to translate and what NOT to touch
- Translate only human-readable text values (titles, text, descriptions, labels, alt text, summaries, HTML text nodes).
- Do NOT change: JSON keys, ids, slugs (unless the task says to add `slug_en`), URLs, `href`/`src` values, file names,
  dates (ISO strings), numbers inside ids, `{B}` placeholders, `kind`, `source`, `origin`, `match`, `schema`, `image`,
  `social` objects (kind/url), names of people, brands, handles, npubs, hashtags, emoji.
- HTML inside strings: keep the exact tag structure, attributes, classes, entities (&nbsp; etc.). Only translate the
  text between tags (and `alt`, `title`, `aria-label` attribute values). Keep link targets.
- Keep the JSON structure identical to the source: same keys, same array lengths and order. Output valid UTF-8 JSON,
  `ensure_ascii=False`, `indent=1`.
- If a value is Polish-language specific and meaningless in English (for example a Polish grammatical case form),
  keep it as is or remove it only if the task says so.

## Typography and numbers
- Polish quotes „ ” -> English “ ”. Apostrophes ’ are fine.
- Decimal comma -> point (27,8% -> 27.8%). Thousands separator (NBSP or space) -> comma (75 800 -> 75,800).
- Dates in running text: "8 stycznia 2026" -> "8 January 2026"; "17 II 2023" -> "17 Feb 2023".
- Polish currency: "zł" -> "PLN" before the number ("PLN 500"), first mention may add "(zloty)".
- Polish institutions: keep the Polish name and add a short English gloss on first use only when it helps
  (Sejm = lower house of parliament, Senat = Senate, Prezydent RP = President of Poland, GUS = Statistics Poland,
  NBP = National Bank of Poland, PJATK = Polish-Japanese Academy of Information Technology, Polskie Radio = Polish Radio).

## Glossary (use consistently)
- Dwadzieścia Jeden: keep as the name. In running text may say "Dwadzieścia Jeden (Twenty-One)" once per page.
- społeczność Bitcoin Only: "Bitcoin Only community"; bitcoinowy maksymalista: "Bitcoin maximalist"; bitcoiner: "bitcoiner"
- altcoiny / sh**coiny: "altcoins" / "sh**coins" (keep the censoring as is)
- fraza odzyskiwania (seed): "recovery phrase (seed)"; self-custody: "self-custody"; klucze: "keys"
- Not your keys, not your coins: keep in English. Don't trust, verify: keep.
- węzeł: "node"; górnik: "miner"; dowód pracy: "proof of work"; sat/satoshi: "sat"/"satoshi"; halving: "halving"
- kantor: "currency exchange office"; bankomat: "ATM"; giełda: "exchange"
- meetup: "meetup"; BitcoinWalk: "BitcoinWalk" (a walk with a talk about Bitcoin); Bitcoin Café: keep
- kronika: "chronicle"; zaprzyjaźnieni: "friends of the community" (short label: "Friends"); nasze projekty: "Our projects"
- zbiórka: "fundraiser"; kampania: "campaign"; list otwarty: "open letter"; poseł: "member of parliament"; senator: "senator"
- "Standard Bitcoina" (Ammous book): "The Bitcoin Standard" (the Polish edition is published by Freedom Publishing)
- Zepsuty pieniądz (Lyn Alden): "Broken Money"; Standard pieniądza dekretowego (Ammous): "The Fiat Standard"
- sieć TwentyOne: "the TwentyOne network"; Armada: keep; Nostr: "Nostr" (NOSTR in podcast titles: keep as written)
- zaproszenie: "invitation"; "Dołącz do Telegrama": "Join on Telegram"; "Napisz do nas": "Write to us"
- Telegram group names: keep (yellowpilled, etc.)
- Place names: Warszawa -> Warsaw, Kraków -> Kraków, Poznań -> Poznań, Wrocław -> Wrocław, Katowice -> Katowice,
  Gdańsk -> Gdańsk, Śląsk -> Silesia, Trójmiasto -> Tricity (Gdańsk, Gdynia, Sopot), Polska -> Poland
- Names of Polish-language books, podcasts, films, organisations: keep the original name and, where it helps a reader,
  add the English meaning once in parentheses, for example: "Bujać! (a Polish podcast, the title means roughly
  "to sway, to have a laugh")" only if the Polish text itself explains the title; otherwise leave the name alone.

## Chronicle tags (kronika.json) mapping
społeczność -> community; meetupy -> meetups; edukacja -> education; technologia -> technology;
"Standard Bitcoina" -> "Bitcoin Standard"; zbiórki -> fundraisers; "Bitcoin FilmFest" -> "Bitcoin FilmFest";
zasoby -> resources; mapa -> map; Polska -> Poland; książki -> books; artykuły -> articles;
city tags: Warszawa -> Warsaw, Kraków, Poznań, Wrocław, Katowice, Gdańsk (keep as is except Warsaw).

## Quality bar
Read like it was written in English by someone who knows the topic. Not word for word. Keep every claim, number and
name. If you are unsure about a fact-bearing phrase (a date, a role, a number) keep the source wording's meaning exactly
and note the doubt in your final report instead of guessing.
