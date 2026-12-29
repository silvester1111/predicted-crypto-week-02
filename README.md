# Sunny Comet Crypto Week Bot

[![make.fun · predicted-crypto-week-02](https://make.fun/badge/predicted-crypto-week-02.svg)](https://make.fun/bounty/predicted-crypto-week-02?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-week-02)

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

## Remaining before submission

1. Owner signs in to predicted.gg with GitHub and completes the profile.
2. Owner creates/claims a fresh paper agent (zero prior fills), sets a logical
   display name, and uploads a custom avatar.
3. Wire the live adapter, place the bind order, and save the signed receipt as
   `PREDICTED.json` in the required `{handle, order, receipt}` shape.
4. Push this repository to a public GitHub repo, record the final commit SHA,
   ensure at least 10 window fills with at least 80% tagged orders, then
   bundle transcripts and submit before 2027-01-04T21:54:00Z.
