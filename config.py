"""Env-driven config. On Railway every value comes from the service's Variables tab.
Locally, set ENV_FILE=/path/to/.env (the project .env works) and the loader fills os.environ."""
import os


def _load_env_file(path):
    for line in open(path):
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"'))


if os.environ.get("ENV_FILE"):
    _load_env_file(os.environ["ENV_FILE"])


def env(key, default=None, required=False):
    v = os.environ.get(key, default)
    if required and not v:
        raise SystemExit(f"missing env var {key}")
    return v


IG_TOKEN = env("IG_ACCESS_TOKEN", required=True)
IG_USER_ID = env("IG_USER_ID", required=True)
IG_USERNAME = env("IG_USERNAME", "imabgold")

TG_TOKEN = env("TELEGRAM_BOT_TOKEN", "")
TG_CHAT = str(env("TELEGRAM_CHAT_ID", ""))

ANTHROPIC_KEY = env("ANTHROPIC_API_KEY", "")
DRAFT_MODEL = env("DRAFT_MODEL", "claude-opus-5-5")
# 2026-11-17: back to medium (was "high" since 2026-10-19). The included API credits ran low before the monthly
# reload, and a comment reply does not need the extra thinking. Set DRAFT_EFFORT=high on Railway to undo.
DRAFT_EFFORT = env("DRAFT_EFFORT", "medium")
# web searches the drafter may run per draft. 2026-11-17: 1 (was 2). Not 0: the drafter's prompt tells it to look
# facts up instead of guessing, so with no search tool it would guess.
WEB_SEARCHES = int(env("WEB_SEARCHES", "1"))

DATA_DIR = env("DATA_DIR", os.path.join(os.path.dirname(__file__), "data"))
POLL_SECONDS = int(env("POLL_SECONDS", "600"))
FAST_POLL_SECONDS = max(15, int(env("FAST_POLL_SECONDS", "30")))   # keyword comments on rules marked "fast"
TZ = env("TZ", "America/Los_Angeles")
DIGEST_HOUR = int(env("DIGEST_HOUR", "9"))
AUTO_POST = env("AUTO_POST", "0") == "1"          # default shadow; set AUTO_POST=1 on Railway to post the auto tier
AUTO_DRAFT = env("AUTO_DRAFT", "0") == "1"        # 2026-10-25: drafts that pass the critic post themselves (Marcus)
MIN_AUTO_GAP = float(env("MIN_AUTO_GAP", "30"))   # seconds between two auto-posted drafts, the only volume guard
CATCHUP_SINCE = env("CATCHUP_SINCE", "2026-10-01")   # unanswered comments this recent get worked through after each poll
CATCHUP_PER_POLL = int(env("CATCHUP_PER_POLL", "3"))
CATCHUP_SECONDS = int(env("CATCHUP_SECONDS", "120"))   # wall-clock cap per poll so Telegram taps are never starved
NEWEST_N = int(env("NEWEST_N", "3"))
RECONCILE_EVERY = max(1, int(env("RECONCILE_EVERY", "6")))   # polls between open-card checks (6 x 10 min = hourly)
RECONCILE_MAX = max(1, int(env("RECONCILE_MAX", "10")))     # newest open cards checked per run
SWEEP_MINUTES = int(env("SWEEP_MINUTES", "60"))    # every reel on the account is swept this often (hot 7 are every POLL_SECONDS)
SWEEP_HOURS = int(env("SWEEP_HOURS", "48"))        # a sweep looks this far back on each reel
POST_GAP_SECONDS = float(env("POST_GAP_SECONDS", "4"))
# pinned cards = Marcus's review queue (2026-11-09): every open card waiting on him, however old. Pins per sync are
# capped (unpins at 3x) so a big backlog goes up over a few polls instead of in one burst.
PIN_PER_RUN = max(1, int(env("PIN_PER_RUN", "25")))
# approved backfill replies (2026-11-10, Marcus: "one every 10 seconds, not minutes"): this far apart, this many per poll
BACKFILL_GAP = max(5.0, float(env("BACKFILL_GAP", "10")))
BACKFILL_PER_POLL = max(1, int(env("BACKFILL_PER_POLL", "40")))

# shortcode:label, same four as track_reels.py
# 2026-10-12 (Marcus): the localhost reel replaces "sexiest thing" (17 comments, quiet)
_FLAG_DEFAULT = ("DdQBUIRuSRM:one thing,Dd-Ss2PI0PB:localhost to .com,"
                 "DddHvD5OgIa:question for the men,DdxZCCmR8i0:greenest flag")
FLAGSHIP = dict(x.split(":", 1) for x in env("FLAGSHIP", _FLAG_DEFAULT).split(",") if x.strip())

# Keyword DMs (2026-12-16, Marc): a comment with a rule's keyword on a rule's reel gets one Private Reply DM
# with "the package", then a short public reply. Rules live in dm_rules.json; an empty list means no DMs at all.
DM_RULES_FILE = env("DM_RULES_FILE", os.path.join(os.path.dirname(__file__), "dm_rules.json"))
DM_DEFAULT_TEXT = env("DM_DEFAULT_TEXT", "here you go 🙌 https://apps.apple.com/ca/app/eclip-short-clips/id6805626398")
# the public reply rotates so Instagram never sees the same text a hundred times
DM_DEFAULT_REPLIES = [x.strip() for x in env("DM_DEFAULT_REPLIES", "sent 🙌 check your DMs (or message requests)|"
                      "just sent it, check your DMs 🙌|sent! might be in your message requests 👀").split("|") if x.strip()]
