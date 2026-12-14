# Kāneʻohe Bay Today — live web app

One file (`index.html`). When someone opens it, their browser pulls fresh data directly from:

- **National Weather Service**: hourly forecast at the harbor, the Oʻahu Windward Waters marine forecast, and active marine advisories (api.weather.gov)
- **NOAA tides**: Mokuoloe station in the bay (api.tidesandcurrents.noaa.gov)
- **Hawaiʻi Department of Health**: brown water advisories (eha-cloud.doh.hawaii.gov)

It then works out the bay rating (1–5), the morning and afternoon sky, the knee-high sandbar window, the tide direction, the sun-behind-the-Koʻolau time and a dive estimate, for today, tomorrow and 7 days. It refreshes every 30 minutes while open. No server and no API keys.

## Put it online (free, about 10 minutes)

1. Create a free GitHub account if you don't have one, then a new **public** repository, e.g. `kaneohebaytoday`.
2. Click **Add file → Upload files**, drop in `index.html`, commit.
3. Go to **Settings → Pages**, set Source to **Deploy from a branch**, branch `main`, folder `/ (root)`, Save.
4. After a minute it's live at `https://YOURNAME.github.io/kaneohebaytoday/`.
5. Optional: buy `kaneohebaytoday.com` and point it at GitHub Pages (Settings → Pages → Custom domain).

On a phone, open the link and use **Share → Add to Home Screen** so it opens like an app.

## Things to tune (top of the script)

- `KOOLAU_ALT = 8.5`: how many degrees of sky the ridge blocks from the harbor. Note the real time the sun disappears and adjust until it matches.
- `KNEE = [1.2, 1.8]`: tide heights (ft) that read as knee-high on the sandbar. Adjust from real visits.
- Rating rules live in `buildDay()`. Every rule is one line, e.g. wind 20+ kt drops two points, seas 14 ft+ caps at 2, a small craft advisory or brown water advisory caps at 2.

## Safety behavior

- If the forecast can't be loaded, the app shows **Forecast unavailable** in gray and never shows a rating.
- If the detailed tide curve fails, it rebuilds one from the day's highs and lows.
- Each failed source shows a warning at the top.

## Notes

- Tested with sample data shaped like the real feeds. First thing to do once it's online: open it and compare against weather.gov and the NOAA tide page.
- The Health Department feed's format isn't formally documented. If it changes, the app says it couldn't check water quality rather than guessing.
- Days past the marine forecast (usually Sat/Sun) use the land forecast and are capped at 4 of 5 as an early outlook.
