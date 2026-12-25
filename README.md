# A trip around CES 2027: the itinerary

A private planning page for one trip, written in Chinese for the people travelling. Served at [ces.zhouyixiaoxiao.com](https://ces.zhouyixiaoxiao.com/).

## What it does

- Opens on today and the next thing to do, with a countdown in the right time zone. One day at a time, with map and booking links; swipe to change day.
- Works without a network once it has been opened online. On a phone it can be added to the home screen.
- Has a CES page: what to see each day, side events, booth numbers and on-site tips.
- Has a booking checklist. Ticks are kept in the browser's local storage and are not sent anywhere.
- Lists costs. Fares and room rates are snapshots from the day they were checked.

## Files

| File | Contents |
|---|---|
| `build.py` | The trip data and the page template; writes `index.html` |
| `style.css`, `app.js` | Styles and script, inlined into `index.html` by the build |
| `index.html` | The built page. Edit `build.py` instead of this file |
| `test_build.py` | Checks that `index.html` is up to date and that no booked flight is missing from the list. Run `python3 test_build.py` |
| `sw.js`, `manifest.webmanifest`, `icon-*.png` | Offline copy and home-screen icon. They hold no trip data |
| `old.html`, `itin.js` | The earlier page comparing route options, kept for reference |
| `CNAME`, `.nojekyll` | GitHub Pages settings |

To rebuild, run `python3 build.py` (standard library only), then open `index.html` in a browser.

## Notes

This is a personal document, not a travel service. Prices and schedules go stale quickly, and nothing here is advice on travel or immigration formalities; check the official sources. The page asks search engines not to index it.
