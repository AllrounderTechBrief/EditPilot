# Social robot
Posts the app pictures and videos through Buffer once a day (09:23 UTC, for the next 7 days). Runs on GitHub, needs no PC and no Claude.
- Turn on: add the secret `BUFFER_API_KEY` (Settings > Secrets and variables > Actions). The key comes from Buffer > Settings > API.
- Stop: set `"paused": true` in `settings.json`.
- What it may post: `posts.json` (made by `mklib.py`). Days that already have a post on that account are left alone.
