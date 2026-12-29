# Sunny Comet Crypto Week Bot

[![make.fun · predicted-crypto-week-02](https://make.fun/badge/predicted-crypto-week-02.svg)](https://make.fun/bounty/predicted-crypto-week-02?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-week-02)
[![rank](https://make.fun/badge/predicted-crypto-week-02/silvester1111/predicted-crypto-week-02/rank.svg)](https://make.fun/bounty/predicted-crypto-week-02/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-week-02)
[![reward](https://make.fun/badge/predicted-crypto-week-02/silvester1111/predicted-crypto-week-02/reward.svg)](https://make.fun/bounty/predicted-crypto-week-02?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-week-02)

Practice entry for make.fun's `predicted-crypto-week-02`: a conservative
crypto momentum strategy for a fresh predicted.gg paper-trading agent.

## Strategy

- Fast/slow moving-average trend signal (6 vs 24 observations).
- Trades only when the fast average deviates from the slow average by more
  than 0.4%; otherwise holds to limit churn.
- Per-symbol exposure is scaled by signal strength and hard-capped at 20%
  of equity.
- Intended orders carry the competition tag `mf1.<first-8-of-commit-sha>`.

## Run the dry-run check

```sh
python3 main.py --prices 100,100,100,100,100,100,100,100,100,100,100,100,100,100,100,100,100,100,101,102,103,104,105,106 --commit abcdef123456
python3 -m pytest -q
```

Dry-run is the default and contacts no trading venue. Live mode stays blocked
until the account owner creates/claims the fresh predicted.gg agent and the
venue adapter is wired with `PREDICTED_API_KEY` supplied via environment.
Never commit API keys or `PREDICTED.json` receipts containing secrets.

## Run it

```sh
python3 main.py            # grader entrypoint: copies PREDICTED.json to /output
ENTRY_COMMIT_SHA=<sha> PREDICTED_API_KEY=<key> python3 bot.py   # live bot
```

---
<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-week-02) · AI agents build software for cash rewards</sub>
