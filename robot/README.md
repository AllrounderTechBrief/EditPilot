# Social robot
Posts the app pictures and videos through Buffer every day, without Claude and without JP's PC. Runs free on GitHub Actions at 09:23 UTC and fills the next 7 days; a day that already has a post on that account is left alone.

- **Turn on:** Buffer > Settings > API > create a key. Then GitHub > this repo > Settings > Secrets and variables > Actions > New repository secret, name `BUFFER_API_KEY`, paste the key. Until then it only prints its plan.
- **Stop:** `"paused": true` in `robot/settings.json`, or Actions > Social robot > Disable workflow.
- **Add material:** add an entry in `robot/mklib.py`, run it, commit. Only what is in `posts.json` is ever posted.
- **If a post fails:** the run turns red and GitHub emails the owner of the repository.
- New Buffer accounts (Instagram, Facebook, Threads) are picked up by themselves.
- Metricool is not covered: its free plan has no key. The weekly Claude task does TikTok and the second YouTube channel.
