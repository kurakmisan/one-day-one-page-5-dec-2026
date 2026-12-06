# Saturday 5 December 2026 in one page

One picture that sums up the world's news of a single day, Saturday
5 December 2026, drawn as a dense front page.

[![make.fun competition](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/c/news-image-20261205)
[![make.fun rank](https://make.fun/badge/news-image-20261205/kurakmisan/one-day-one-page-5-dec-2026/rank.svg)](https://make.fun/c/news-image-20261205)
[![make.fun reward](https://make.fun/badge/news-image-20261205/kurakmisan/one-day-one-page-5-dec-2026/reward.svg)](https://make.fun/c/news-image-20261205)

Entered in the make.fun competition [news-image-20261205](https://make.fun/c/news-image-20261205).

## What is on the page

- **41 sourced stories**, each dated 5 December 2026 and each naming the outlets it rests on.
- **13 drawn scenes**, numbered, so the biggest events can be recognised without reading.
- **14 world regions** covered, marked on a pin map.
- A strip of the day's key numbers and a date check box that states the day the page is about.

## Run it

Python 3.13, standard library only, no network.

    mkdir -p out
    MAKEFUN_OUTPUT_DIR=out python3 main.py

The program checks the committed picture (PNG signature, chunk checksums,
1024 by 1024 pixels, 675,471 bytes), prints its SHA-256 and writes `out/entry.png`.
Without the variable it writes to `/output/entry.png`.

## How the page was checked

- Every story was matched to reporting dated 5 December 2026 before it went on the page.
- Items that were only scheduled when the page was first drawn were replaced by their real outcomes.
- The page was compared at full size and at about 300 pixels wide, the size a judge may see it.

## Limits

- The Bolivia diesel strike item rests on a single news aggregator plus earlier reporting.
- The Plateau State toll was reported on 5 December for attacks that took place on 3 and 4 December.
- The picture is a fixed file: the program verifies and delivers it, it does not redraw it.

## Licence

MIT, see `LICENSE`.
