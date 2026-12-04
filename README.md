# WHOOP Wrapped kit

Turns your year of WHOOP numbers into a 10-slide animated story in the style of Spotify Wrapped. It's built to run inside a normal Claude chat with the [Tarin](https://trainonai.com) connector: Claude pulls your WHOOP data through Tarin, writes `data.json`, then runs this kit and shows the result as an artifact.

```
python3 wrapped.py data.json > wrapped.html
```

- Python standard library only. No installs.
- The output is one self-contained HTML file with the images inlined, because Claude artifacts block remote images.
- Tap the right side of a slide or press the right arrow to go forward. Tap the left side or press the left arrow to go back. P pauses.
- Any section set to `null` in `data.json` is skipped. See `data.example.json` for the fields.

The full guide and prompt are in the Athlete AI Community on Skool.

Tarin isn't affiliated with WHOOP. WHOOP and the WHOOP logo are trademarks of WHOOP, Inc.
