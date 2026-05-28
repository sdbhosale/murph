"""Central configuration for the murph audio-learning pipeline."""
import os
from pathlib import Path

# --- Paths -------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "state"
LOGS = STATE / "logs"
SCRIPTS_OUT = STATE / "scripts"
DOCS = ROOT / "docs"
AUDIO = DOCS / "audio"
WORK = ROOT / "work"          # scratch (gitignored)
MODELS = ROOT / "models"      # TTS model files (gitignored, fetched in setup)

for _p in (LOGS, SCRIPTS_OUT, AUDIO, WORK, MODELS):
    _p.mkdir(parents=True, exist_ok=True)

# --- Podcast / feed identity -------------------------------------------------
SITE_BASE = os.environ.get("MURPH_SITE_BASE", "https://sdbhosale.github.io/murph")
FEED_URL = f"{SITE_BASE}/feed.xml"
AUDIO_BASE = f"{SITE_BASE}/audio"
COVER_URL = f"{SITE_BASE}/cover.jpg"

PODCAST_TITLE = "Murph: Embodied AI Field Notes"
PODCAST_AUTHOR = "Murph"
PODCAST_OWNER_EMAIL = os.environ.get("MURPH_OWNER_EMAIL", "noreply@example.com")
PODCAST_DESC = (
    "A daily deep dive into one paper or talk from the frontier of "
    "vision-language-action models, vision-language models, physical AI, "
    "embodied AI, and general robotics intelligence. Each topic is explored "
    "in two linked ~25-minute episodes, in the spirit of a CoRL / RSS "
    "paper session. Built and narrated automatically overnight."
)
PODCAST_CATEGORY = "Technology"
PODCAST_LANGUAGE = "en-us"

# --- Audio -------------------------------------------------------------------
TTS_ENGINE = os.environ.get("MURPH_TTS_ENGINE", "kokoro")  # "kokoro" | "elevenlabs"
KOKORO_VOICE = os.environ.get("MURPH_KOKORO_VOICE", "af_heart")
KOKORO_SPEED = float(os.environ.get("MURPH_KOKORO_SPEED", "1.0"))
TTS_JOBS = int(os.environ.get("MURPH_TTS_JOBS", "0"))  # 0 = auto (all CPUs)
ELEVENLABS_VOICE_ID = os.environ.get("MURPH_ELEVENLABS_VOICE_ID", "JBFqnCBsd6RMkjVDRZzb")
ELEVENLABS_MODEL = os.environ.get("MURPH_ELEVENLABS_MODEL", "eleven_turbo_v2_5")
MP3_BITRATE_KBPS = int(os.environ.get("MURPH_MP3_BITRATE", "48"))  # mono speech
SAMPLE_RATE = 24000  # Kokoro native sample rate

# --- Retention ---------------------------------------------------------------
KEEP_EPISODES = int(os.environ.get("MURPH_KEEP_EPISODES", "30"))

# --- Discovery ---------------------------------------------------------------
ARXIV_CATEGORIES = ["cs.RO", "cs.CV", "cs.LG", "cs.AI"]
# Keywords used to score arXiv candidates for relevance to the field.
RELEVANCE_KEYWORDS = [
    "vision-language-action", "vision language action", "vla",
    "vision-language model", "vlm", "embodied", "manipulation",
    "robot policy", "robot learning", "imitation learning",
    "diffusion policy", "humanoid", "dexterous", "generalist robot",
    "world model", "affordance", "grasp", "sim-to-real", "teleoperation",
    "foundation model robot", "action model", "physical intelligence",
    "navigation", "locomotion", "multimodal", "language-conditioned",
]
DISCOVER_MAX_CANDIDATES = int(os.environ.get("MURPH_MAX_CANDIDATES", "40"))
DISCOVER_LOOKBACK_DAYS = int(os.environ.get("MURPH_LOOKBACK_DAYS", "10"))
