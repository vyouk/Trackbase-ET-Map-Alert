# et-map-alert

Get a desktop or phone alert the moment a specific map starts on a
[Wolfenstein: Enemy Territory](https://en.wikipedia.org/wiki/Wolfenstein:_Enemy_Territory)
server. It works by polling the server's status page on
[trackbase.net](https://et.trackbase.net), reading the **Current map** field, and
firing an alert when that map matches one of your watched names.

By default it watches the F|A Recruiting server for **Minas Tirith** and **River Port**,
but the server and map list are easy to change.

## How it works

- Reads the live **Current map** value from the trackbase server page every 60 seconds.
- Matches against a list of case-insensitive keywords, so `minas` catches
  `Minas Tirith FP 3` and any other version.
- Alerts only on the *transition into* a watched map, so you aren't spammed every
  minute while it's playing. It tracks which map you're on, so a direct
  Minas Tirith → River Port switch still fires.

## Requirements

- Python 3.8+
- [`requests`](https://pypi.org/project/requests/) and
  [`beautifulsoup4`](https://pypi.org/project/beautifulsoup4/)
- Optional: [`plyer`](https://pypi.org/project/plyer/) for desktop pop-up notifications

```bash
pip install requests beautifulsoup4
pip install plyer        # optional, for desktop pop-ups
```

## Usage

```bash
python3 minas_watch.py
```

Leave the terminal open — the script has to keep running to keep watching. An
always-on machine (or a Raspberry Pi) is ideal. Press `Ctrl+C` to stop.

## Configuration

Edit the `CONFIG` block at the top of `minas_watch.py`:

| Setting | What it does |
| --- | --- |
| `SERVER_URL` | The trackbase server page to monitor. |
| `MAP_KEYWORDS` | List of case-insensitive substrings to watch, e.g. `["minas", "river port"]`. |
| `POLL_SECONDS` | How often to check. 60s is gentle on trackbase; don't go much faster. |
| `ALERT_TERMINAL_BELL` | Beep the terminal and print a banner. |
| `ALERT_DESKTOP_POPUP` | Desktop notification (requires `plyer`). |
| `ALERT_NTFY` | Phone push via [ntfy.sh](https://ntfy.sh) — no account needed. |
| `ALERT_RUN_COMMAND` | Run a shell command when a watched map starts. |

### Phone notifications

For alerts when you're away from your computer, set `ALERT_NTFY = True`, change
`NTFY_TOPIC` to something unique, then install the free **ntfy** app and subscribe
to that same topic. You'll get a push notification anywhere.

## Notes

- Polling every 60 seconds is intentionally polite. Please don't hammer trackbase.
- If trackbase changes its page layout, the script prints a notice instead of
  crashing. Open an issue if the parser stops finding the current map.

## License

[MIT](LICENSE)
