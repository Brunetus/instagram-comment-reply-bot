# @imabgold comment bot

Always-on worker on Railway. Every 10 minutes it reads new comments on the 3 newest reels + the 4 flagships, and
every hour (`SWEEP_MINUTES`) it sweeps every other reel on the account. It auto-replies to emoji/one-word reactions
and sends everything else to Marcus on Telegram with a Sonnet draft and Approve / Edit / Skip buttons. No scheduled
digest (`DIGEST_HOUR=-1`); `/status` and `/digest` on demand.

Files: `bot.py` loop · `classify.py` tiers · `draft.py` Sonnet · `ig.py` Graph API · `tg.py` Telegram · `state.py` sqlite.

## Deploy (first time, ~15 min, all by Marcus)

1. **Telegram bot**: message @BotFather → `/newbot` → name it (e.g. `imabgold_replies_bot`) → copy the token.
   Open your new bot, press Start, send `hi`.
2. **Chat id**: `TELEGRAM_BOT_TOKEN=<token> python3 -m bot.whoami` (run from `src/`) → prints `TELEGRAM_CHAT_ID=...`.
3. **Anthropic key**: console.anthropic.com → API keys → create one for "imabgold-bot".
4. **Railway**: from `src/bot/`
   ```bash
   railway login
   railway init          # new project, name it imabgold-bot
   railway up            # builds the Dockerfile and deploys
   ```
   Then in the Railway dashboard → the service:
   - **Variables**: paste every key from `.env.example` (IG token + user id from the project `.env`).
   - **Volume**: add one, mount path `/data` (keeps the sqlite db across deploys).
   - Redeploy once after adding variables.
5. Telegram should say "🤖 bot online". Send `/status`.

Updates later: edit the code, then from `src/bot`: `python3 build_history.py && railway up --service imabgold-bot --no-gitignore`.
`--no-gitignore` matters: `history.json` (other people's comments, built from the comment dumps) is gitignored so it never reaches the public repo, but it must ship in the image; `.dockerignore` governs the upload.

## Rehearsal before deploy (no posting, no Telegram)
```bash
cd src && ENV_FILE=../.env ANTHROPIC_API_KEY=... python3 -m bot.dry_run 2 5
```
Shows how the last 2 days of real comments would have been tiered and drafts 5 flagged ones.

## Guardrails (what the bot will never do)
- Graph API only. Never hides, deletes, likes, follows, or touches a browser session.
- DMs only through keyword rules in `dm_rules.json` (see below). The file ships empty: no rules, no DMs.
- Posts only (a) the auto tier when `AUTO_POST=1`, (b) what Marcus approved or typed on Telegram.
- Re-fetches the thread right before every post; if Marcus already replied in the app, it stands down.
- One reply per comment, ever. First sight of a reel records existing comments and acts on none of them.
- Every decision is a row in `/data/bot.db` with a status.

## Telegram
`/status` `/pause` `/resume` `/sweep` `/help`. Tap Edit on a card, then just type your text as the next message to post that instead of the draft (replying directly to the card works too).
Pinned cards are the review queue: every card still waiting on Marcus is pinned (silently), and it is unpinned as soon as it is settled by a tap, a typed reply, the catch-up, an answer in the app, or a deletion.
`/pause` stops reading comments and auto-posting; your own taps and typed replies still post while paused.
`AUTO_POST` defaults to `0` (shadow) if the variable is missing, so a misconfigured deploy never auto-posts.

## Keyword DMs (comment a word, get the link)
`dm_rules.json` is a list of rules Marcus sets per reel:
```json
[{"reel": "Dg5sCGyt9DW", "keywords": ["ECLIP"], "dm": "here you go 🙌 <link>", "reply": ["sent 🙌 check your DMs", "just sent it 🙌"]}]
```
`dm` and `reply` are optional (defaults: `DM_DEFAULT_TEXT`, `DM_DEFAULT_REPLIES` in config.py, the Eclip App Store
link); `reply` may be a list, one is picked per comment. Keywords need 2+ letters. A comment on that reel containing a
keyword as a whole word (any case, not an @mention) gets one Instagram Private Reply DM, then the short public reply.
Rule reels among the newest ~28 posts are read every poll (DM within `POLL_SECONDS`); older ones only on the hourly
sweep. Crude comments and comments seen at a reel's first sight never get a DM (except on
a reel its rule was waiting for, below). `AUTO_POST=0` (shadow) sends none.
- A rule can be written before its reel is posted: leave out `reel` and give `caption_has` (phrases the caption must all
  contain, letters and digits compared) plus a `since`/`until` posting window. It attaches to the first matching post only,
  remembers it, and moves only if that post is gone and another matches (deleted and reposted). Comments left before the
  bot first saw that reel get the DM too. `/status` shows a rule still waiting for its reel.
- One DM per person per reel; a second keyword comment from them is skipped quietly.
- Meta's limits: one Private Reply per comment, within 7 days of it. Non-followers get it in Message Requests.
- A refused or timed-out DM is never retried: it becomes a Telegram card so Marcus can DM by hand. So does a sent DM
  whose public reply didn't post.
- Only the rule's own reply text may say "check your DMs", and only once Instagram accepted that comment's DM;
  everywhere else (drafts, catch-up, backfill) the content guard still blocks DM promises.
- Change the rules, then redeploy (`railway up`). `/status` lists the live rules.
