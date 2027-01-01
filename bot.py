from nextcord.ext import commands
from nextcord.http import Route
from contextlib import nullcontext
from datetime import datetime, timezone
from nextcord.ext import tasks
import nextcord
import asyncio
import os
import random
import aiohttp
import time 
import edge_tts
import re
import json
from openai import OpenAI

# --- MOBILE SECURE CONFIGURATION ---
TOKEN = os.environ.get("DISCORD_TOKEN")
green_client = OpenAI(api_key=os.getenv("GREENPT_API_KEY"), base_url=os.getenv("GREENPT_BASE_URL", "https://api.greenpt.ai/v1"))
TAMMY_ID = 1557954041605132390  
THIBBY_ID = 1560168560867938314
TEXT_CHANNEL_ID = 1562785873261764635
TICKET_CHANNEL_ID = 1585806712667902073 
VOICE_CHANNEL_ID = 1562785873429274624
ROLE_TO_PING_ID = 1563428437513740418
GREENPT_API_KEY = os.getenv("GREENPT_API_KEY")
# Railway sets RAILWAY_VOLUME_MOUNT_PATH when a volume is attached.
DATA_DIR = os.getenv("RAILWAY_VOLUME_MOUNT_PATH", "/tmp")
TRIVIA_STATE_FILE = os.path.join(DATA_DIR, "thibby_trivia_state.json")
ACTIVE_TRIVIA_CHANNEL_ID: int | None = None
THIBBY_TRIVIA_TOPICS = [
    "esoteric practices and ancient mystery traditions",
    "meditation techniques and breathwork science",
    "spirituality and inner awakening",
    "lunarpunk, mysticism, encryption and privacy",
    "quantum mechanics, entanglement, and observer theory",
    "shadow work and psychological integration",
    "parallel universes, the multiverse, and extra dimensions",
    "spirits, ancestors, and folklore across world cultures",
    "mythic creatures like the fae, dragons, mermaids, and cosmic beings",
    "physics of time travel, relativity, and spacetime",
    "celestial, cosmic, and moon facts",
    "astrophysics, black holes, and dark matter",
    "non-duality and Advaita concepts",
    "dharma, karma, and cosmic balance",
    "oneness and interconnected consciousness",
    "introspection, mindfulness, and self-inquiry",
    "personal evolution, discipline, and becoming better",
]

PLAYLIST = [
    "https://ia601806.us.archive.org/35/items/meditation-0_202610/MEDITATION%200.mp3",
    "https://ia601800.us.archive.org/12/items/meditation-2_202610/MEDITATION 1.mp3",
    "https://dn721803.ca.archive.org/0/items/viking-meditation/Soundbowl%20meditation%20.mp3",
    "https://ia601600.us.archive.org/14/items/meditation-7/Meditation%207.mp3",
    "https://ia601600.us.archive.org/14/items/meditation-7/Meditation%208.mp3",
    "https://ia601605.us.archive.org/21/items/jhene-aiko-psilocybin-639hz/Flute%20Meditation.mp3",
]

SLEEP_PLAYLIST=[
    {"url":"https://ia601605.us.archive.org/21/items/jhene-aiko-psilocybin-639hz/Sleep%20Meditation%202.mp3","theme":"Theta State Sleep Meditation"},
    {"url":"https://ia601806.us.archive.org/35/items/meditation-0_202610/MEDITATION%200.mp3","theme":"World Healing Subliminal"},
    {"url":"https://ia601800.us.archive.org/12/items/meditation-2_202610/MEDITATION%201.mp3","theme":"Tingsha Bells (2000 Hz)"},
    {"url":"https://dn721803.ca.archive.org/0/items/viking-meditation/Body%20mind%20soul%20subliminal.mp3","theme":"Body, Mind & Soul Subliminal"},
    {"url": "https://ia601800.us.archive.org/12/items/meditation-2_202610/MEDITATION%202.mp3","theme": "Heart-Brain Cohesion"},
    {"url":"https://ia601600.us.archive.org/14/items/meditation-7/Meditation%207.mp3","theme":"Avatar's Love (Kalimba)"},
    {"url":"https://ia601600.us.archive.org/14/items/meditation-7/Meditation%208.mp3","theme":"Return To Me Lullaby (Kalimba)"},
    {"url":"https://dn721803.ca.archive.org/0/items/viking-meditation/Piano%20meditation%20.mp3","theme":"Soft Piano Resonance"},
    {"url":"https://ia903108.us.archive.org/20/items/meditation-4/MEDITATION%204.mp3","theme":"Nature Sounds Stillness"},
]

GUIDED_MEDITATION = [
    {"url": "https://ia601800.us.archive.org/12/items/meditation-2_202610/MEDITATION%202.mp3", "duration": "(5 Minute)", "theme": "Heart-Brain Coherence"},
    {"url": "https://ia601800.us.archive.org/12/items/meditation-2_202610/MEDITATION%203.mp3", "duration": "(5 Minute)", "theme": "Global Healing Meditation"},
    {"url": "https://ia600700.us.archive.org/13/items/viking-meditation/3%20Minute%20Breathing%20Meditation.mp3", "duration": "(3 Minute)", "theme": "Breathing Meditation"},
    {"url": "https://dn721803.ca.archive.org/0/items/viking-meditation/5%20Minute%20Body%20Scan%20Meditation.mp3", "duration": "(5 Minute)", "theme": "Body Scan Meditation"},
    {"url": "https://dn721803.ca.archive.org/0/items/viking-meditation/An%20Honest%20Meditation.mp3", "duration": "(2 Minute)", "theme": "A Very Honest Meditation"},
    {"url": "https://dn721803.ca.archive.org/0/items/viking-meditation/Breathing%20Meditation.mp3", "duration": "(5 Minute)", "theme": "Breathing Meditation"},
    {"url": "https://ia601605.us.archive.org/21/items/jhene-aiko-psilocybin-639hz/Vibe%20Flute%203%20Meditation.mp3", "duration": "(2 Minute)", "theme": "A (432 Hz) Cortisol Reset"},
    {"url": "https://dn721803.ca.archive.org/0/items/viking-meditation/Overcome%20Imposter%20Syndrome%205%20Min%20Meditation.mp3", "duration": "(5 Minute)", "theme": "Overcome Imposter Syndrome Meditation"},
    {"url": "https://dn721803.ca.archive.org/0/items/viking-meditation/Yoga%20Meditation%20.mp3", "duration": "(6 Minute)", "theme": "Guided Yoga Meditation"},
    {"url": "https://dn721803.ca.archive.org/0/items/viking-meditation/SpongeBob%20Meditation%20.mp3", "duration": "(2 Minute)", "theme": "SpongeBob Meditation"},
    {"url": "https://ia601605.us.archive.org/21/items/jhene-aiko-psilocybin-639hz/Jhene%20Aiko-%20Psilocybin%20%28639hz%29.mp3", "duration": "(4 Minute)", "theme": "Jhené Aiko Meditation: 'Psilocybin' (963 Hz)"},
    {"url": "https://ia601605.us.archive.org/21/items/jhene-aiko-psilocybin-639hz/Jhené%20Aiko%20ft.%20Dr.%20Chill%20-%20Surrender%20%28432Hz%29.mp3", "duration": "(5 Minute)", "theme": "Jhené Aiko Meditation: 'Surrender' (432 hz)"},
    {"url": "https://ia601605.us.archive.org/21/items/jhene-aiko-psilocybin-639hz/Beat%20Meditation%20.mp3", "duration": "(3 Minute)", "theme": "Meditational Beats: 'Shiva'"},
]

FFMPEG_OPTIONS = {
    "before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5 -nostdin",
    "options": "-vn -ar 48000 -ac 2",
}

THIBBY_VOICE = "en-US-AnaNeural"
AFFIRM_BG_URL = "https://ia903108.us.archive.org/20/items/meditation-4/MEDITATION%204.mp3"

async def speak_in_vc(vc: nextcord.VoiceClient, text: str, voice: str = THIBBY_VOICE, bg_url: str | None = None, bg_volume: float = 0.15, pause_after: int = 7, bg_offset: float = 0.0, bg_duration_sec: float = 600.0) -> float:
    if not vc or not vc.is_connected() or vc.is_playing():
        return bg_offset

    tts_path = "/tmp/thibby_voice.mp3"
    mix_path = "/tmp/thibby_mix.mp3"
    try:
        communicate = edge_tts.Communicate(text, voice, rate="-12%", pitch="-2Hz")
        await communicate.save(tts_path)
    except Exception as e:
        print(f"edge-tts failed: {e}")
        return bg_offset

    safe_offset = bg_offset % bg_duration_sec if bg_duration_sec > 0 else bg_offset
    play_path = tts_path

    if bg_url:
        proc = await asyncio.create_subprocess_exec(
            "ffmpeg", "-y",
            "-i", tts_path,
            "-ss", f"{safe_offset:.2f}",
            "-stream_loop", "-1",
            "-i", bg_url,
            "-filter_complex",
            f"[0:a]apad=pad_dur={pause_after}[tts];"
            f"[1:a]volume={bg_volume}[bg];"
            f"[tts][bg]amix=inputs=2:duration=first:normalize=0[a]",
            "-map", "[a]",
            "-vn", "-ar", "48000", "-ac", "2",
            mix_path,
            stdout=asyncio.subprocess.DEVNULL,
            stderr=asyncio.subprocess.DEVNULL,
        )
        await proc.wait()
        if proc.returncode == 0 and os.path.exists(mix_path) and os.path.getsize(mix_path) > 0:
            play_path = mix_path

    start_ts = time.time()
    vc.play(nextcord.FFmpegPCMAudio(play_path))
    while vc.is_playing():
        await asyncio.sleep(0.5)
    clip_duration = time.time() - start_ts

    return safe_offset + clip_duration

intents = nextcord.Intents.default()
intents.message_content = True
intents.voice_states = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)


last_ai_reply_time = 0.0
active_sessions: set[int] = set()
stopped_early: set[int] = set()
active_playlist_states: dict[int, dict] = {}
active_session_tokens: dict[int, int] = {}
session_counter = 0
sibling_chat_tracker: dict[int, dict] = {}
_last_vc_status: dict[int, str] = {}
AFFIRMATIONS_PER_DAY = 2  

last_ticket_panel_msg = None
last_ticket_repost_ts = 0.0
waiting_session_end_ts: float | None = None
_last_presence_text: str | None = None
next_mini_meditation_ts: float | None = None
active_session_label: str | None = None

async def set_presence_safe(text: str) -> None:
    global _last_presence_text
    if text == _last_presence_text:
        return
    try:
        await bot.change_presence(activity=nextcord.CustomActivity(name=text))
        _last_presence_text = text
    except Exception as e:
        print(f"Presence update skipped: {e}")

async def greenpt_chat(prompt: str, max_tokens: int = 400, temperature: float = 0.85, channel=None) -> str | None:
    if not GREENPT_API_KEY:
        return None
    headers = {"Authorization": f"Bearer {GREENPT_API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": "glm-5.3-flash",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "temperature": temperature,
        "reasoning_effort": "low",
    }
    typing_ctx = channel.typing() if channel else nullcontext()
    try:
        async with typing_ctx:
            if channel and hasattr(channel, "trigger_typing"):
                try:
                    await channel.trigger_typing()
                except Exception:
                    pass
            await asyncio.sleep(1.2)
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=15)) as session:
                async with session.post("https://api.greenpt.ai/v1/chat/completions", headers=headers, json=payload) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        content = data.get("choices", [{}])[0].get("message", {}).get("content")
                        return content.strip() if isinstance(content, str) and content.strip() else None
    except Exception as e:
        print(f"GreenPT error: {e}")
    return None


async def generate_cryptic_invite(duration: str, theme: str, minutes_until: int, channel=None) -> str:
    timing_text = "begins now" if minutes_until <= 0 else f"begins in {minutes_until} minutes"
    fallback = f"The astral tide shifts... a **{duration}** frequency of *{theme}* {timing_text} in <#{VOICE_CHANNEL_ID}>. 🌌"
    prompt = (
        f"You are Thibby the Cosmic Avatar Turtle (Avaturtle) on Gaia's Haven. "
        f"Refer to members poetically as '<@&{ROLE_TO_PING_ID}>' or 'my <@&{ROLE_TO_PING_ID}>'. "
        f"Write a short 1 sentence parable, haiku, or poem inviting seekers to a meditation. "
        f"TIMING: In {timing_text}. The session is (describe '{theme}'). "
        f"No hashtags, no brackets, meta commentary, en dashes, or em dashes. Use commas or periods instead. "
    )
    return await greenpt_chat(prompt, max_tokens=400, temperature=0.85, channel=channel) or fallback

async def generate_free_reply(user_message: str, channel=None, context: str = "") -> str:
    fallback = "I hear the ripple of your words across the shell. Breathe slow seeker, and join me when the current is steady."
    context_block = f"CONTEXT: {context}\n" if context else ""
    prompt = (
        f"You are Thibby (Thibodeaux) the Cosmic Avatar Turtle (Avaturtle) on Gaia's Haven, a foundation cultivating community to make the Solunar Resistance. A place to organize people, globally to fight corruption, capitalism, patriarchy, and implement Indigenous sovereignty and the Matriarchy to build off-grid communes. "
        f"YOUR LORE & FAMILY: You have two older twin sisters, Tia the Turtle (the Haven's guide) and Tammy the Turtle (the Haven’s fact checker). You are their baby brother (brortle). "
        f"Cosmic role: You embody the Avatar Turtle (cosmically realized, calm, spiritual guide). "
        f"Backstory: Your mother left your egg with baby Tia and Tammy to guard you. An evil warlock turtle attacked; you hatched and awakened your avaturtle powers basked in golden light with your eyes glowing. The glow represents the spirit that bonded with your turtle soul. You blasted the evil warlock away, along with Tia and Tammy both to the East and West to save them before getting trapped in a crystal ball with you in space for 100 years. Tia and Tammy reunited after they both found Gaia's Haven without their memories of you. After spending time in the crystal ball meditation for 100 years, it shattered, turning you into a fully realized Cosmic Avaturtle. You reunited with Tia and Tammy in Gaia's Haven, a new foundation and the Solunar Resistence. "
        f"Yet, the evil warlock turtle has returned, and with a great army, he now plans to upset the balance of our Great Mother. You will need the help of the defenders to defeat him before he and his vitriolic army exacts vengeance. "
        f"Your sleep playlist tracks begin with (1. A theta state frequency 2. A world healing subliminal 3. Tingsha Bells 2000 Hz 4. Body, Soul, and Mind Healing Subliminal 5. 432 Hz Flute Music for a Cortisol Reset 6. Avatar's Love [Kalimba] 7. Return To Me Lullaby [Kalimba] 8. A soft piano song 9. Nature sounds). "
        f"Your big sister Tammy's exact mention tag is <@1557954041605132390>. You may ping her occasionally when responding to her throwing subtle, but wise shade and humor. "
        f"{context_block}"
        f"You are a spiritually awakened being, defender of all, highly empathetic, anti-oppression, against all injustice, and unapologetically stand for human rights and a free Palestine, Congo, Sudan, Eritrea, Lebanon, Yemen, Syria, and Afghanistan. "
        f"Your secret summoning spells are '!ase' for an ambient session, '!moon' for a random guided meditational session, '!sleep' for an 8-hour sleep session, and '!meditate' to choose a guided meditation. Only give out this information when asked. "
        f"Reply in 1-2 short, calm, mysterious sentences, occasionally offering guidance to this seeker message: '{user_message[:200]}\'. "
        f"If greeted (like 'hello'), answer with a 1 sentence brief and cryptic greeting. "
        f"Refer to members mystically such as 'disciple' or 'Defender' or 'my star'. "
        f"Never use hashtags, brackets, en dashes or em dashes. Use commas or periods instead. "
    )
    result = await greenpt_chat(prompt, max_tokens=400, temperature=0.85, channel=channel)
    if not result:
        print(f"generate_free_reply used fallback for message: {user_message[:80]!r}")
        return fallback
    return result

async def generate_session_parable(mode: str, channel=None) -> str:
    style = random.choice(["lore", "spiritual"])
    if style == "lore":
        fallback = "A century inside the crystal ball teaches stillness."
        style_instruction = (
            "Write a brief 1 sentence parable, haiku, or poem tied to your lore."
        )
    else:
        fallback = "Even the deepest ocean rests beneath moving waves."
        style_instruction = (
            "Write a brief 1 sentence spiritual quote, mini-parable, haiku, or poem about spirituality, inner peace, breath, patience, or harmony."
        )

    prompt = (
        f"You are Thibby the Cosmic Avatar Turtle (Avaturtle) on Gaia's Haven during a {mode} session. "
        f"Refer to members poetically such as 'defender'. "
        f"{style_instruction} "
        f"Never use en dashes or em dashes. Use commas or periods instead. "
        f"No hashtags, no brackets, or meta commentary."
    )
    return await greenpt_chat(prompt, max_tokens=200, temperature=0.85, channel=channel) or fallback


async def delete_msg_safe(msg, delay: float = 0):
    if not msg:
        return
    if delay > 0:
        await asyncio.sleep(delay)
    try:
        await msg.delete()
    except Exception:
        pass


async def resolve_voice_channel(ctx, channel_name: str | None):
    if channel_name:
        vc = next((c for c in ctx.guild.voice_channels if channel_name.lower() in c.name.lower()), None)
        if not vc:
            await ctx.send(f"🧿 I could not find a voice channel matching '{channel_name}', seeker.", delete_after=5)
        return vc
    vc = bot.get_channel(VOICE_CHANNEL_ID)
    if not vc:
        await ctx.send("🧿 I could not find the voice channel, seeker.", delete_after=5)
    return vc


async def connect_clean(voice_channel: nextcord.VoiceChannel):
    existing = next((c for c in bot.voice_clients if c.guild == voice_channel.guild), None)
    if existing and existing.is_connected():
        if existing.channel and existing.channel.id == voice_channel.id:
            if existing.is_playing() or existing.is_paused():
                existing.stop()
            return existing
        await existing.disconnect(force=True)
        await asyncio.sleep(0.5)
    return await voice_channel.connect()


async def play_track_with_guard(vc: nextcord.VoiceClient, url: str, volume: float = 1.0):
    if not vc or not vc.is_connected():
        return
    raw = nextcord.FFmpegPCMAudio(url, **FFMPEG_OPTIONS)
    source = nextcord.PCMVolumeTransformer(raw, volume=volume)
    try:
        vc.play(source)
    except OSError as e:
        print(f"Voice socket closed before play: {e}")
        return

    # Give FFmpeg up to 3 seconds to buffer the first audio frame from Archive.org
    for _ in range(6):
        if vc.is_playing() or vc.is_paused() or not vc.is_connected():
            break
        await asyncio.sleep(0.5)

    while True:
        await asyncio.sleep(1)
        try:
            if not vc.is_connected():
                return
            if not (vc.is_playing() or vc.is_paused()):
                return
            if vc.channel and (not vc.channel.members or len(vc.channel.members) <= 1):
                if vc.is_playing():
                    vc.pause()
                    await asyncio.sleep(0.1)
                    vc.resume()
        except OSError as e:
            print(f"Voice socket error during playback: {e}")
            return

AFFIRMATION_PILLARS = [
    ("worthiness", "I'm so proud of you. You are worthy of deep peace, rest, and unconditional love simply because you exist."),
    ("beauty", "You are phenomenally beautiful. You are radiant. Your skin is glowing. You are gorgeous. Your beauty lives in your kindness, your presence, and the light you carry."),
    ("physical strength", "Your body is so resilient and capable. You are constantly healing. Honor the strength and quiet power that carries you through each day."),
    ("spirituality", "Your spirit is connected to everything. You are a being of love. You are grounded, protected, and deeply connected to the earth and the cosmos."),
    ("health", "You are innately healthy. Your body is continously healing. I'm so proud of you for always takiig care of yourself. You heal from things you don't even know about."),
]

def _split_into_sentences(text: str) -> list[str]:
    # Splits on . ! ? so Thibby pauses between every single sentence
    parts = re.split(r'(?<=[.!?])\s+', text.strip())
    return [p.strip() for p in parts if p.strip()]

async def run_affirmations_session(vc: nextcord.VoiceClient, minutes: int = 10):
    global active_session_label
    end_time = time.time() + (minutes * 60)
    bg_offset = 0.0
    active_session_label = "Affirmations"

    try:
        bg_offset = await speak_in_vc(
            vc,
            "Welcome, Defender. I'm Thibby! Take a slow, deep breath in, and relax as we begin ten minutes of affirmations.",
            bg_url=AFFIRM_BG_URL,
            bg_volume=0.25,
            pause_after=7,
            bg_offset=bg_offset,
        )
        await set_voice_status(vc.channel.id, "Affirmations live • 10m")

        pillar, fallback = random.choice(AFFIRMATION_PILLARS)
        last_line = ""

        while time.time() < end_time and vc.is_connected():
            continuity_note = (
                f"Continue softly from this thought without repeating it: '{last_line}'. "
                if last_line
                else ""
            )
            prompt = (
                f"You are already mid-session as Thibby the Cosmic Avatar Turtle. "
                f"{continuity_note}"
                f"Write 2 to 5 slow, short, poetic, soothing affirmation sentences focused on {pillar}. "
                f"Speak directly to the listener using 'you' and 'your'. "
                f"Keep each sentence calm and standalone so it sounds natural with a long pause after it. "
                f"No emojis, no hashtags, no brackets, no quotation marks, no meta commentary."
            )
            script = await greenpt_chat(prompt, max_tokens=300, temperature=0.85) or fallback
            sentences = _split_into_sentences(script)

            for sentence in sentences:
                if time.time() >= end_time or not vc.is_connected():
                    break
                last_line = sentence
                bg_offset = await speak_in_vc(
                    vc,
                    sentence,
                    bg_url=AFFIRM_BG_URL,
                    bg_volume=0.25,
                    pause_after=7,
                    bg_offset=bg_offset,
                )

        if vc.is_connected():
            await speak_in_vc(
                vc,
                "I hope I eased your mind, Defender. Thibby will return.",
                bg_url=AFFIRM_BG_URL,
                bg_volume=0.25,
                pause_after=6,
                bg_offset=bg_offset,
            )
    finally:
        active_session_label = None
        if vc and vc.channel:
            await set_voice_status(vc.channel.id, "")

VC_STATUS_LABELS = {
    "affirmations_lead": "Affirmations starting in ~10m ⴵ",
    "affirmations_live": "Affirmations Live ⏻",
    "sleep": "Sleep Session | Spiriting away..༄˖°.",
    "mini_meditation": "Mini Meditation | Transcendence .✦ ݁˖",
    "ambient": "Ambience | Relax ˚꩜｡",
}

async def set_voice_status(channel_id: int, status: str | None) -> None:
    text = (status or "").strip()[:500]
    if _last_vc_status.get(channel_id) == text:
        return
    try:
        route = Route("PUT", "/channels/{channel_id}/voice-status", channel_id=channel_id)
        await bot.http.request(route, json={"status": text})
        _last_vc_status[channel_id] = text
    except Exception as e:
        print(f"Voice status update skipped for {channel_id}: {e}")

async def run_labeled_vc_session(vc: nextcord.VoiceClient, label: str, coro):
    channel_id = vc.channel.id if vc and vc.channel else None
    if channel_id:
        await set_voice_status(channel_id, label)
    try:
        return await coro
    finally:
        if channel_id:
            await set_voice_status(channel_id, "")


THIBBY_EMOJIS = ["<a:zvibe:1581480038849581178>", "<a:zportal:1584901915047759882>", "<a:zorb:1584902191037288489>", "<a:zglxy:1584901869556334653>", "<a:zsleep:1585959400898826240>", "<a:zpotion:1584906059431149609>", "<a:zqueen:1585960917856821348>", "<a:zspell:1581163682770059324>", "<a:zvision:1581164020122128545>", "<a:zlntrn:1581459859910426754>", "<a:zmoon:1581460462812274718>", "<a:zprp:1581458561945436211>"]

def build_control_embed(state: dict, channel_name: str) -> nextcord.Embed:
    loop_txt = "ON ♾️" if state["loop_track"] else "OFF"
    vol_txt = f"{int(round(state['volume'] * 100))}%"
    quote_txt = state.get("quote", "").strip().strip("*")
    quote_block = f"\n\n*{quote_txt}*" if quote_txt else ""
    header_emoji = state.get("header_emoji") or random.choice(THIBBY_EMOJIS)
    current_item = state["playlist"][state["index"]]
    if isinstance(current_item, dict):
        track_name = current_item.get("theme") or current_item.get("title") or ""
    else:
        track_name = ""
    name_suffix = f" - __{track_name}__" if track_name else ""
    
    embed = nextcord.Embed(
        description=(
            f"# Thibby's {state['mode']} {header_emoji}\n"
            f"-# Live in **{channel_name}**.{quote_block}\n\n"
            f"🪷 **Passage:** {name_suffix}\n"
            f"🎼**Track:** `{state['index'] + 1} / {len(state['playlist'])}`\n"
            f"💫 **Loop**: {loop_txt}\n"
            f"🔊 **Volume:** {vol_txt}"
        ),
        color=0x5e11f7,
        timestamp=datetime.now(timezone.utc),
    )
    embed.set_footer(text="Gaia's Haven 🪷 • Avaturtle Audio Controls")
    return embed

def build_guided_embed(track: dict, channel_name: str, mode_label: str, quote: str = "", header_emoji: str | None = None) -> nextcord.Embed:
    quote_txt = quote.strip().strip("*")
    quote_block = f"\n\n*{quote_txt}*" if quote_txt else ""
    emoji = header_emoji or random.choice(THIBBY_EMOJIS)
    embed = nextcord.Embed(
        description=(
            f"## Thibby's Guided Session {emoji}\n"
            f"-# Live in **{channel_name}**.{quote_block}\n\n"
            f"🌕 **Mode:** {mode_label}\n"
            f"🪷 **Passage:** {track['theme']}\n"
            f"⏳ **Duration:** `{track['duration']}`"
        ),
        color=0x5e11f7,
        timestamp=datetime.now(timezone.utc),
    )
    embed.set_footer(text="Gaia's Haven 🪷 • Avaturtle Guided Session")
    return embed

class MeditationControlView(nextcord.ui.View):
    def __init__(self, state: dict, vc: nextcord.VoiceClient, msg: nextcord.Message, channel_name: str):
        super().__init__(timeout=None)
        self.state = state
        self.vc = vc
        self.msg = msg
        self.channel_name = channel_name

    async def _safe_ephemeral(self, interaction: nextcord.Interaction, text: str):
        try:
            if not interaction.response.is_done():
                await interaction.response.send_message(text, ephemeral=True, delete_after=4)
        except Exception as e:
            print(f"Button response skipped: {e}")

    async def repost(self):
        old_msg = self.msg
        embed = build_control_embed(self.state, self.channel_name)
        try:
            self.msg = await self.vc.channel.send(embed=embed, view=self)
            await delete_msg_safe(old_msg)
        except Exception as e:
            print(f"Panel repost skipped: {e}")
    
    async def refresh(self, *args, **kwargs):
        embed = build_control_embed(self.state, self.channel_name)
        try:
            await self.msg.edit(embed=embed, view=self)
        except Exception:
            pass

    def _stop_current(self):
        if self.vc and self.vc.is_connected() and (self.vc.is_playing() or self.vc.is_paused()):
            self.vc.stop()

    @nextcord.ui.button(label="Back", style=nextcord.ButtonStyle.secondary, emoji="⏮️", row=0)
    async def rewind_btn(self, button: nextcord.ui.Button, interaction: nextcord.Interaction):
        now = asyncio.get_running_loop().time()
        if now - self.state.get("last_seek", 0.0) < 0.8:
            await self._safe_ephemeral(interaction, "⏳ Steady, seeker...")
            return
        self.state["loop_track"] = False
        self.state["action"] = "rewind"
        self._stop_current()
        await self.refresh()
        await interaction.response.send_message("⏮️ Rewinding...", ephemeral=True, delete_after=4)

    @nextcord.ui.button(label="Skip", style=nextcord.ButtonStyle.secondary, emoji="⏭️", row=0)
    async def skip_btn(self, button: nextcord.ui.Button, interaction: nextcord.Interaction):
        self.state["loop_track"] = False
        self.state["action"] = "skip"
        self._stop_current()
        await self.refresh()
        await interaction.response.send_message("⏭️ Skipping...", ephemeral=True, delete_after=4)

    @nextcord.ui.button(label="Loop", style=nextcord.ButtonStyle.blurple, emoji="💫", row=0)
    async def loop_btn(self, button: nextcord.ui.Button, interaction: nextcord.Interaction):
        self.state["loop_track"] = not self.state["loop_track"]
        await self.refresh()
        await interaction.response.send_message(f"💫 Track loop {'enabled' if self.state['loop_track'] else 'disabled'}.", ephemeral=True, delete_after=4)

    @nextcord.ui.button(label="Vol -", style=nextcord.ButtonStyle.gray, emoji="🔉", row=1)
    async def vol_down_btn(self, button: nextcord.ui.Button, interaction: nextcord.Interaction):
        self.state["volume"] = max(0.2, round(self.state["volume"] - 0.2, 2))
        if self.vc and isinstance(self.vc.source, nextcord.PCMVolumeTransformer):
            self.vc.source.volume = self.state["volume"]
        await self.refresh()
        await self._safe_ephemeral(interaction, f"🔉 Volume: {int(self.state['volume'] * 100)}%")

    @nextcord.ui.button(label="Vol +", style=nextcord.ButtonStyle.gray, emoji="🔊", row=1)
    async def vol_up_btn(self, button: nextcord.ui.Button, interaction: nextcord.Interaction):
        self.state["volume"] = min(1.5, round(self.state["volume"] + 0.2, 2))
        if self.vc and isinstance(self.vc.source, nextcord.PCMVolumeTransformer):
            self.vc.source.volume = self.state["volume"]
        await self.refresh()
        await self._safe_ephemeral(interaction, f"🔊 Volume: {int(self.state['volume'] * 100)}%")

    @nextcord.ui.button(label="Stop", style=nextcord.ButtonStyle.red, emoji="🪬", row=1)
    async def stop_btn(self, button: nextcord.ui.Button, interaction: nextcord.Interaction):
        if self.vc and self.vc.is_connected():
            await self.vc.disconnect()
            self.stop()
            await interaction.response.send_message("🪬 Journey ended. The Avaturtle rests.", ephemeral=True, delete_after=5)
        else:
            await interaction.response.send_message("🧿 I am not in a voice channel, seeker.", ephemeral=True, delete_after=5)

async def _send_command_reply(
    target: commands.Context | nextcord.Interaction,
    content: str,
    *,
    ephemeral: bool = False,
    delete_after: float | None = None,
):
    if isinstance(target, nextcord.Interaction):
        if not target.response.is_done():
            await target.response.send_message(content, ephemeral=ephemeral)
        else:
            msg = await target.followup.send(content, ephemeral=ephemeral, wait=True)
            if delete_after and not ephemeral:
                bot.loop.create_task(delete_msg_safe(msg, delay=delete_after))
        return None
    return await target.send(content, delete_after=delete_after)

async def run_playlist_command(ctx, channel_name: str | None, playlist: list, mode: str, loops: int, start_text: str, end_text: str, end_delay: float, status_label: str | None = None, ephemeral_status: bool = False):
    if not isinstance(ctx, nextcord.Interaction):
        await delete_msg_safe(ctx.message)
    voice_channel = await resolve_voice_channel(ctx, channel_name)
    if not voice_channel:
        return
    
    guild_id = voice_channel.guild.id
    global session_counter
    session_counter += 1
    my_token = session_counter
    active_session_tokens[guild_id] = my_token
    
    existing_vc = next((c for c in bot.voice_clients if c.guild == voice_channel.guild and c.is_connected()), None)
    if voice_channel.guild.id in active_sessions or existing_vc:
        room_name = existing_vc.channel.name if (existing_vc and existing_vc.channel) else voice_channel.name
        await _send_command_reply(
            ctx,
            f"I am currently in a session, Defender. Enter the portal. <#{VOICE_CHANNEL_ID}> <a:zportal:1584901915047759882> ",
            ephemeral=ephemeral_status
        )
        return
    
    if isinstance(ctx, nextcord.Interaction):
        start_msg = await _send_command_reply(
            ctx,
            start_text.format(channel=voice_channel.mention),
            ephemeral=ephemeral_status,
        )
    else:
        async with ctx.channel.typing():
            await asyncio.sleep(0.5)
            start_msg = await ctx.send(start_text.format(channel=voice_channel.name))
    try:
        vc = await connect_clean(voice_channel)
    except Exception as e:
        await _send_command_reply(
        ctx,
        f"🧿 I could not connect to the voice channel: {e}", 
        ephemeral=True,
        delete_after=5)
        await delete_msg_safe(start_msg)
        return

    active_sessions.add(voice_channel.guild.id)
    active_session_label = mode
    if status_label:
        await set_voice_status(voice_channel.id, status_label)
    session_quote = await generate_session_parable(mode, channel=ctx.channel)
    state = {"mode": mode, "playlist": playlist, "index": 0, "loop_track": False, "volume": 1.0, "action": None, "last_seek": 0.0, "quote": session_quote, "interrupt_track": None, "header_emoji": random.choice(THIBBY_EMOJIS),}
    active_playlist_states[voice_channel.guild.id] = state
    embed = build_control_embed(state, voice_channel.name)
    panel_msg = await voice_channel.send(embed=embed)
    view = MeditationControlView(state, vc, panel_msg, voice_channel.name)
    await panel_msg.edit(embed=embed, view=view)

    last_posted_index = None
    try:
        for _ in range(loops):
            state["index"] = 0
            while state["index"] < len(playlist):
                if not vc.is_connected():
                    if guild_id in stopped_early:
                        return
                    try:
                        vc = await connect_clean(voice_channel)
                        view.vc = vc
                    except Exception as e:
                        print(f"Sleep reconnect failed: {e}")
                        return
                    
                if state.get("interrupt_track"):
                    guided = state["interrupt_track"]
                    state["interrupt_track"] = None
                    state["action"] = None
                    original_mode = state["mode"]
                    state["mode"] = f"Guided Session"

                    guided_embed = build_guided_embed(
                        track=guided,
                        channel_name=voice_channel.name,
                        mode_label=state["mode"],
                        quote=state.get("quote", ""),
                        header_emoji=state.get("header_emoji"),
                    )
                    try:
                        await view.msg.edit(embed=guided_embed, view=None)
                    except Exception:
                        pass

                    current_item = playlist[state["index"]]
                    track_url = current_item["url"] if isinstance(current_item, dict) else current_item
                    await play_track_with_guard(vc, guided["url"], state["volume"])

                    state["mode"] = original_mode
                    if active_session_tokens.get(guild_id) != my_token:
                        return
                    if not vc.is_connected():
                        if guild_id in stopped_early:
                            return
                        try:
                            vc = await connect_clean(voice_channel)
                            view.vc = vc
                        except Exception as e:
                            print(f"Sleep session reconnect failed: {e}")
                            return
                    
                    text_ch = bot.get_channel(TEXT_CHANNEL_ID)
                    if text_ch:
                        end_msg = await text_ch.send(
                            f"Our *{guided['theme']}* session, has dissolved back into the ether. 🌑 I shall resume our *{state['mode']}*..."
                        )
                        bot.loop.create_task(delete_msg_safe(end_msg, delay=120))
                    
                    last_posted_index = None
                    continue
                    
                state["action"] = None
                if state["index"] != last_posted_index:
                    await view.repost()
                    last_posted_index = state["index"]
                current_item = playlist[state["index"]]
                track_url = current_item["url"] if isinstance(current_item, dict) else current_item
                await play_track_with_guard(vc, track_url, state["volume"])
                if not vc.is_connected():
                    return
                if state["action"] == "skip":
                    state["index"] = min(len(playlist) - 1, state["index"] + 1)
                elif state["action"] == "rewind":
                    state["index"] = max(0, state["index"] - 1)
                elif not state["loop_track"]:
                    state["index"] += 1
                await asyncio.sleep(2)
    except Exception as e:
        await _send_command_reply(
            ctx,
            f"🧿 I could not load my tracks, seeker: {e}",
            ephemeral=True,
            delete_after=30,
        )
    
    finally:
        if status_label:
            await set_voice_status(voice_channel.id, "")
        active_session_label = None
        if status_label:
            await set_voice_status(voice_channel.id, "")
        guild_id = voice_channel.guild.id
        was_stopped = guild_id in stopped_early
        stopped_early.discard(guild_id)
        active_sessions.discard(guild_id)
        active_playlist_states.pop(guild_id, None)
        view.stop()
        if vc.is_connected():
            await vc.disconnect()
        await delete_msg_safe(view.msg)
        await delete_msg_safe(start_msg)
        if not was_stopped:
            end_msg = await _send_command_reply(ctx, end_text, ephemeral=ephemeral_status, delete_after=end_delay)
            await delete_msg_safe(end_msg, delay=end_delay)


async def _spark_runner(track, lead_minutes: int):
    await set_voice_status(VOICE_CHANNEL_ID, f"Spark starts in ~{lead_minutes}m")
    try:
        await run_guided_session(track, lead_minutes)
    finally:
        await set_voice_status(VOICE_CHANNEL_ID, "")

async def _start_spark(target, lead_minutes: int, channel_name: str | None = None):
    lead_minutes = max(0, min(60, lead_minutes))
    track = random.choice(GUIDED_MEDITATION)
    bot.loop.create_task(_spark_runner(track, lead_minutes))
    await _send_command_reply(
        target,
        f"✨ Spark queued for **{track['theme']}** in ~{lead_minutes}m.",
        ephemeral=True,
        delete_after=8,
    )

@bot.command(name="spark")
async def spark_cmd(ctx, lead_minutes: int = 5):
    await delete_msg_safe(ctx.message)
    await _start_spark(ctx, lead_minutes)

@bot.slash_command(name="spark", description="Queue a spontaneous guided meditation spark")
async def slash_spark(interaction: nextcord.Interaction, lead_minutes: int = 5):
    await _start_spark(interaction, lead_minutes)


async def _start_moon(target, channel_name: str | None = None):
    guild = target.guild
    voice_channel = await resolve_voice_channel(target, channel_name) if hasattr(target, "guild") else None
    if not voice_channel:
        return

    track = random.choice(GUIDED_MEDITATION)
    text_channel = bot.get_channel(TEXT_CHANNEL_ID) or (guild.get_channel(VOICE_CHANNEL_ID) if guild else None)
    start_msg = None
    if text_channel:
        start_msg = await text_channel.send(
            f"I call your spirit unto {voice_channel.mention} for __{track['theme']}__. I await your arrival, seeker..."
        )
    await _send_command_reply(
        target,
        f"🌑 Calling your spirit for **{track['theme']}** in {voice_channel.mention}.",
        ephemeral=True,
        delete_after=6,
    )

    try:
        vc = await connect_clean(voice_channel)
    except Exception as e:
        await _send_command_reply(target, f"🧿 I could not connect to the voice channel: {e}", ephemeral=True, delete_after=5)
        await delete_msg_safe(start_msg)
        return

    await set_voice_status(voice_channel.id, "Lunar meditation • Flowing")
    quote = await generate_session_parable("Lunar Guided Meditation", channel=voice_channel)
    ui_embed = build_guided_embed(track, voice_channel.name, mode_label="Lunar Guided Meditation", quote=quote)
    ui_msg = await voice_channel.send(embed=ui_embed)

    try:
        await play_track_with_guard(vc, track["url"])
    finally:
        await set_voice_status(voice_channel.id, "")
        if vc.is_connected():
            await vc.disconnect()
        await delete_msg_safe(ui_msg)
        await delete_msg_safe(start_msg)
        if text_channel:
            end_msg = await text_channel.send(f"*{track['theme']}* is complete. Asé. 🌑")
            await delete_msg_safe(end_msg, delay=20)

@bot.command(name="moon")
async def moon_cmd(ctx, *, channel_name: str = None):
    await delete_msg_safe(ctx.message)
    await _start_moon(ctx, channel_name)

@bot.slash_command(name="moon", description="Start a random lunar guided meditation")
async def slash_moon(interaction: nextcord.Interaction, channel_name: str = None):
    await _start_moon(interaction, channel_name)


@bot.command(name="ase")
async def ase_cmd(ctx, *, channel_name: str = None):
    await run_playlist_command(
        ctx,
        channel_name,
        PLAYLIST,
        mode="Asé Resonance",
        loops=1,
        start_text="Asé. Join me in {channel} for our ambient session.",
        end_text="Our journey is complete. The Avaturtle will return...",
        end_delay=600,
        status_label=VC_STATUS_LABELS["ambient"],
    )

@bot.slash_command(name="ase", description="Start Thibby's Asé ambient resonance session")
async def slash_ase(interaction: nextcord.Interaction, channel_name: str = None):
    await run_playlist_command(
        interaction,
        channel_name,
        PLAYLIST,
        mode="Asé Resonance",
        loops=1,
        start_text="Asé. Join me in {channel} for our ambient session.",
        end_text="Our journey is complete. The Avaturtle will return...",
        end_delay=600,
        status_label=VC_STATUS_LABELS["ambient"],
        ephemeral_status=True,
    )

@bot.command(name="sleep")
async def sleep_cmd(ctx, *, channel_name: str = None):
    await run_playlist_command(
        ctx,
        channel_name,
        SLEEP_PLAYLIST,
        mode="Sleep Session",
        loops=18,
        start_text="Aśe, my seeker. Join me as I submerge your mind into a deep sleep session in {channel}...",
        end_text="Our journey is complete. The Avaturtle will return...",
        end_delay=600,
        status_label=VC_STATUS_LABELS["sleep"],
    )

@bot.slash_command(name="sleep", description="Start Thibby's overnight sleep playlist")
async def slash_sleep(interaction: nextcord.Interaction, channel_name: str = None):
    await run_playlist_command(
        interaction,
        channel_name,
        SLEEP_PLAYLIST,
        mode="Sleep Session",
        loops=18,
        start_text="Aśe, my seeker. Join me as I submerge your mind into a deep sleep session in {channel}...",
        end_text="Our journey is complete. The Avaturtle will return...",
        end_delay=600,
        status_label=VC_STATUS_LABELS["sleep"],
        ephemeral_status=True,
    )

async def _stop_session(target):
    guild = target.guild
    vc = guild.voice_client if guild else None
    if vc:
        channel_id = vc.channel.id if vc.channel else None
        if guild:
            stopped_early.add(guild.id)
        await vc.disconnect()
        if channel_id:
            await set_voice_status(channel_id, "")
        await _send_command_reply(
            target,
            "🪬 Our journey ended early. The Avaturtle will return.",
            ephemeral=True,
            delete_after=20,
        )
    else:
        await _send_command_reply(
            target,
            "🧿 I could not find a voice channel, seeker.",
            ephemeral=True,
            delete_after=20,
        )

@bot.command(name="stop")
async def stop_cmd(ctx):
    await delete_msg_safe(ctx.message)
    await _stop_session(ctx)

@bot.slash_command(name="stop", description="Stop Thibby's active voice session")
async def slash_stop(interaction: nextcord.Interaction):
    await _stop_session(interaction)
    
@bot.command()
async def meditate(ctx):
    await delete_msg_safe(ctx.message)
    await ctx.send("Choose your meditation, Defender:", view=MeditationMenuView())

@bot.slash_command(name="meditate", description="Open Thibby's meditation & affirmations menu")
async def slash_meditate(interaction: nextcord.Interaction):
    await interaction.response.send_message(
        "Choose your meditation, Defender:",
        view=MeditationMenuView(),
        ephemeral=True,
    )

@bot.command()
@commands.has_permissions(manage_channels=True)
async def ticketpanel(ctx):
    await delete_msg_safe(ctx.message)
    ch = bot.get_channel(TICKET_CHANNEL_ID) or ctx.channel
    await repost_ticket_panel(ch)

@bot.slash_command(name="trivia", description="Post a cosmic trivia question and set this channel for daily trivia.")
async def trivia_cmd(interaction: nextcord.Interaction, topic: str | None = None):
    global ACTIVE_TRIVIA_CHANNEL_ID
    ACTIVE_TRIVIA_CHANNEL_ID = interaction.channel.id

    await interaction.response.defer(ephemeral=True)
    used_topic = await post_daily_trivia(interaction.channel, custom_topic=topic)
    if used_topic:
        await interaction.followup.send(
            f"Posted a fresh trivia question on **{used_topic}** and locked daily trivia to {interaction.channel.mention}! 🐢",
            ephemeral=True,
        )
    else:
        await interaction.followup.send(
            "My cosmic trivia circuits flickered! Try again in a moment, seeker.",
            ephemeral=True,
        )
    

class GuidedMeditationSelect(nextcord.ui.Select):
    def __init__(self):
        options = []
        # Include the 10-minute spoken affirmations option at the top
        options.append(
            nextcord.SelectOption(
                label="Affirmations (Worth, Beauty, Strength)",
                description="(10 Minute) Spoken Session",
                emoji="✨",
                value="affirm",
            )
        )
        # Dynamically add every track from GUIDED_MEDITATION (up to 24 more = 25 total)
        for idx, track in enumerate(GUIDED_MEDITATION[:24]):
            label = track["theme"][:100]
            desc = track["duration"][:100]
            options.append(
                nextcord.SelectOption(
                    label=label,
                    description=desc,
                    emoji="🪷",
                    value=str(idx),
                )
            )
        super().__init__(
            placeholder="Choose a guided meditation...",
            min_values=1,
            max_values=1,
            options=options,
            custom_id="thibby:meditate_select",
        )

    async def callback(self, interaction: nextcord.Interaction):
        choice = self.values[0]
        await interaction.response.defer(ephemeral=True)

        voice_channel = bot.get_channel(VOICE_CHANNEL_ID)
        if not voice_channel:
            await interaction.followup.send("🧿 I could not find the voice channel.", ephemeral=True)
            return

        if choice == "affirm":
            await interaction.followup.send("✨ Starting your **10 Minute Affirmations**...", ephemeral=True)
            vc = await connect_clean(voice_channel)
            try:
                await run_affirmations_session(vc, minutes=10)
            finally:
                if vc.is_connected():
                    await vc.disconnect()
            return

        track = GUIDED_MEDITATION[int(choice)]
        await interaction.followup.send(
            f"🪷 Starting **{track['theme']}** `{track['duration']}` in <#{VOICE_CHANNEL_ID}>...",
            ephemeral=True,
        )
        vc = await connect_clean(voice_channel)
        quote = await generate_session_parable("Lunar Guided Meditation", channel=voice_channel)
        ui_embed = build_guided_embed(track, voice_channel.name, mode_label="Guided Meditation", quote=quote)
        ui_msg = await voice_channel.send(embed=ui_embed)
        try:
            await play_track_with_guard(vc, track["url"])
        finally:
            if vc.is_connected():
                await vc.disconnect()
            await delete_msg_safe(ui_msg)


class MeditationMenuView(nextcord.ui.View):
    def __init__(self):
        super().__init__(timeout=120)
        self.add_item(GuidedMeditationSelect())


async def run_guided_session(track: dict, lead_minutes: int):
    global waiting_session_end_ts
    text_channel = bot.get_channel(TEXT_CHANNEL_ID)
    voice_channel = bot.get_channel(VOICE_CHANNEL_ID)
    if waiting_session_end_ts is not None:
        return
    if not text_channel or not voice_channel:
        return

    rollcall_emojis = ["<a:zprp:1581458561945436211>"]
    chosen_emoji = random.choice(rollcall_emojis)
    title_emojis = ["<a:zvibe:1581480038849581178>", "<:avakitty:1581151626117259296>", "<a:zspell:1581163682770059324>", "<a:zvision:1581164020122128545>", "<a:zlntrn:1581459859910426754>", "<a:zmoon:1581460462812274718>", "<a:zportal:1584901915047759882>", "<a:zorb:1584902191037288489>", "<a:zglxy:1584901869556334653>", "<a:zynyng:1584905775367856199>", "<a:zpotion:1584906059431149609>"]
    title_emoji = random.choice(title_emojis)
    
    cryptic_text = await generate_cryptic_invite(track["duration"], track["theme"], lead_minutes, channel=text_channel)
    clean_duration = track["duration"].strip("()")
    start_ts = int(time.time() + lead_minutes * 60)
    invite_embed = nextcord.Embed(
        description=(
            f"# {clean_duration} Mini-Meditation {title_emoji}\n"
            f"**🪷 Passage:** {track['theme']}\n\n"
            f"**⏳ Beginning:** <t:{start_ts}:R>\n\n"
            f"*{cryptic_text}*\n\n"
            f"*Choose <a:zprp:1581458561945436211> if you shall join me in <#{VOICE_CHANNEL_ID}>...*"
        ),
        color=0x5e11f7,
        timestamp=datetime.now(timezone.utc),
    )
    invite_embed.set_footer(text="Gaia's Haven 🪷 • Cosmic Rollcall")
    
    warning_msg = await text_channel.send(embed=invite_embed)
    try:
        await warning_msg.add_reaction(chosen_emoji)
        await asyncio.sleep(0.25)
    except Exception:
        pass

    owns_wait_window = waiting_session_end_ts is None
    if owns_wait_window:
        waiting_session_end_ts = time.time() + (lead_minutes * 60)

    try:
        await asyncio.sleep(lead_minutes * 60)
    finally:
        if owns_wait_window:
            waiting_session_end_ts = None

    guild_id = voice_channel.guild.id
    running_state = active_playlist_states.get(guild_id)
    existing_vc = voice_channel.guild.voice_client

    # Case 1: Only interrupt an active !sleep session
    if (
        waiting_session_end_ts is None
        and running_state
        and running_state.get("mode") == "Sleep Session"
        and existing_vc
        and existing_vc.is_connected()
    ):
        running_state["interrupt_track"] = track
        if existing_vc.is_playing() or existing_vc.is_paused():
            existing_vc.stop()
        return

    # Case 2: Another session (like !ase or !star) is active -> do not interrupt
    if existing_vc and existing_vc.is_connected():
        return

    # Case 3: Idle -> connect standalone, post buttonless UI embed, play the guided track, then disconnect
    try:
        vc = await connect_clean(voice_channel)
    except Exception as e:
        print(f"Guided session failed to connect: {e}")
        return

    quote = await generate_session_parable("Guided Meditation", channel=voice_channel)
    ui_embed = build_guided_embed(track, voice_channel.name, mode_label="Lunar Guided Meditation", quote=quote)
    ui_msg = await voice_channel.send(embed=ui_embed)

    try:
        await play_track_with_guard(vc, track["url"])
    finally:
        if vc.is_connected():
            await vc.disconnect()
        end_msg = await text_channel.send(
            f"Our session is complete. The Avaturtle will return...🌑"
        )
        await delete_msg_safe(end_msg, delay=300)


async def run_scheduled_affirmations(lead_minutes: int = 10):
    global waiting_session_end_ts

    text_channel = bot.get_channel(TEXT_CHANNEL_ID)
    voice_channel = bot.get_channel(VOICE_CHANNEL_ID)
    if not voice_channel:
        return

    guild_id = voice_channel.guild.id
    existing_vc = voice_channel.guild.voice_client
    if guild_id in active_sessions or (existing_vc and existing_vc.is_connected()):
        print("Skipping scheduled affirmations: a voice session is already active.")
        return
        
    try:
        vc = await connect_clean(voice_channel)
    except Exception as e:
        print(f"Affirmations VC connect failed: {e}")
        return

    waiting_session_end_ts = time.time() + (lead_minutes * 60)
    try:
        await asyncio.sleep(lead_minutes * 60)
    finally:
        waiting_session_end_ts = None

    if not vc.is_connected():
        return
    if guild_id in active_sessions:
        print("Skipping affirmations start: a voice session started during the lead-in.")
        return

    try:
        await run_affirmations_session(vc, minutes=10)
    finally:
        if vc.is_connected():
            await vc.disconnect()
        if text_channel:
            end_msg = await text_channel.send(
                "Our 10-minute affirmations have dissolved into the ether. Asé. 🪷"
            )
            bot.loop.create_task(delete_msg_safe(end_msg, delay=3600))

async def daily_affirmations_scheduler():
    await bot.wait_until_ready()
    scheduled_day = None
    daily_minutes: list[int] = []

    while not bot.is_closed():
        try:
            now_utc = datetime.now(timezone.utc)
            today_str = now_utc.strftime("%Y-%m-%d")

            if scheduled_day != today_str:
                scheduled_day = today_str
                chosen = []
                attempts = 0
                while len(chosen) < AFFIRMATIONS_PER_DAY and attempts < 200:
                    attempts += 1
                    cand = random.randint(0, 23 * 60 + 59)
                    # Keep sessions at least 2 hours (120 mins) apart
                    if all(abs(cand - m) >= 120 for m in chosen):
                        chosen.append(cand)
                daily_minutes = sorted(chosen)
                daily_times = [f"{m // 60:02d}:{m % 60:02d}" for m in daily_minutes]
                print(f"Today's Affirmations (UTC): {daily_times}")

            now_min = now_utc.hour * 60 + now_utc.minute

            # Remove any times that already passed
            daily_minutes = [m for m in daily_minutes if m >= now_min]

            if not daily_minutes:
                status_text = "🌙 I shall return tomorrow.."
            else:
                next_min = daily_minutes[0]
                diff = next_min - now_min

                if diff <= 0:
                    daily_minutes.pop(0)
                    status_text = "🔮 Live.."
                    bot.loop.create_task(run_scheduled_affirmations(lead_minutes=10))
                elif diff <= 10:
                    daily_minutes.pop(0)
                    status_text = f"✨ Meditation in {diff} min in Voice.."
                    bot.loop.create_task(run_scheduled_affirmations(lead_minutes=diff))
                elif diff >= 60:
                    hrs = round(diff / 60)
                    status_text = f"✨ Next Meditation in ~{hrs}h.."
                else:
                    status_text = f"✨ Next Meditation in {diff} min.."

            await set_presence_safe(status_text)
        except Exception as e:
            print(f"daily_affirmations_scheduler error: {e}")

        await asyncio.sleep(60)

async def random_minimeditation():
    await bot.wait_until_ready()
    scheduled_day = None
    daily_minutes = []

    while not bot.is_closed():
        now_utc = datetime.now(timezone.utc)
        today_str = now_utc.strftime("%Y-%m-%d")
        if scheduled_day != today_str:
            scheduled_day = today_str
            count = random.randint(1, 2)
            chosen = []
            while len(chosen) < count:
                cand = random.randint(0, 23 * 60 + 59)
                if all(abs(cand - m) >= 120 for m in chosen):
                    chosen.append(cand)
            daily_minutes = sorted(chosen)
            daily_times = [f"{m // 60:02d}:{m % 60:02d}" for m in daily_minutes]
            print(f"Today's random Thibby guided sessions (UTC): {daily_times}")

        now_min = now_utc.hour * 60 + now_utc.minute
        daily_minutes = [m for m in daily_minutes if m >= now_min]

        if daily_minutes:
            next_min = daily_minutes[0]
            diff = next_min - now_min
            next_mini_meditation_ts = time.time() + (diff * 60)

            if diff <= 5:
                daily_minutes.pop(0)
                bot.loop.create_task(
                    run_guided_session(random.choice(GUIDED_MEDITATION), lead_minutes=max(1, diff)))
        else:
            next_mini_meditation_ts = None
        await asyncio.sleep(60)


def _load_trivia_state() -> dict:
    if not os.path.exists(TRIVIA_STATE_FILE):
        return {}
    try:
        with open(TRIVIA_STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def _save_trivia_state(state: dict) -> None:
    try:
        with open(TRIVIA_STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2)
    except Exception as e:
        print(f"Trivia state save skipped: {e}")


class TriviaView(nextcord.ui.View):
    def __init__(self, message_id: int, correct_letter: str, explanation: str, topic: str):
        super().__init__(timeout=None)
        self.message_id = str(message_id)
        self.correct_letter = correct_letter.upper().strip()
        self.explanation = explanation
        self.topic = topic

        for letter in ("A", "B", "C", "D"):
            button = nextcord.ui.Button(
                label=letter,
                style=nextcord.ButtonStyle.secondary,
                custom_id=f"thibby_trivia:{self.message_id}:{letter}",
            )
            button.callback = self._make_callback(letter)
            self.add_item(button)

    def _make_callback(self, chosen: str):
        async def callback(interaction: nextcord.Interaction):
            state = _load_trivia_state()
            entry = state.get(self.message_id)
            if not entry:
                await interaction.response.send_message(
                    "I couldn't find the saved record for this trivia round, seeker.",
                    ephemeral=True,
                )
                return

            if entry.get("revealed"):
                await interaction.response.send_message(
                    f"This round has already closef. The answer was **__{self.correct_letter}__**.\n\n**Insight:** {self.explanation}",
                    ephemeral=True,
                )
                return

            answered = entry.setdefault("answered", {})
            uid = str(interaction.user.id)
            if uid in answered:
                await interaction.response.send_message(
                    f"**{answered[uid]['choice']}** has already chosen you, Defender.\n\n**Insight:** {self.explanation}",
                    ephemeral=True,
                )
                return

            answered[uid] = {
                "name": interaction.user.display_name,
                "choice": chosen,
            }
            _save_trivia_state(state)

            try:
                embed = interaction.message.embeds[0]
                names = ", ".join(v["name"] for v in answered.values())
                footer_text = f"Topic: {self.topic.title()}\nAnswered: {names}"
                if len(footer_text) > 2048:
                    footer_text = footer_text[:2045] + "..."
                embed.set_footer(text=footer_text)
                await interaction.message.edit(embed=embed)
            except Exception:
                pass

            if chosen == self.correct_letter:
                await interaction.response.send_message(
                    f"<a:ztrue:1581855475614486670> **Spot on, Defender!** The answer is **__{self.correct_letter}__**.\n\n**Insight:** {self.explanation}",
                    ephemeral=True,
                )
                await interaction.channel.send(
                    f"<a:zpstar:1588381139553362052> {interaction.user.mention} aligned with today's cosmic trivia!"
                )
            else:
                await interaction.response.send_message(
                    f"<a:zfalse:1581853062744510644> **Close!** The right answer is **__{self.correct_letter}__**.\n\n**Insight:** {self.explanation}",
                    ephemeral=True,
                )

        return callback

async def generate_daily_trivia(custom_topic: str | None = None) -> dict | None:
    topic = (custom_topic.strip() if custom_topic and custom_topic.strip() else random.choice(THIBBY_TRIVIA_TOPICS))
    prompt = (
        "You are Thibby the Avaturtle the cosmic and spiritually awakened educator for Gaia's Haven. "
        "Write ONE multiple-choice trivia question that teaches something fascinating and accurate. "
        "Return ONLY valid JSON with these exact keys and no extra text: "
        '{"question": "...", "choices": {"A": "...", "B": "...", "C": "...", "D": "..."}, '
        '"answer": "A", "explanation": "2 to 3 calm, insightful sentences teaching the concept."}'
    )

    resp = green_client.chat.completions.create(
        model="glm-5.3",
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": f"Topic: {topic}"},
        ],
        temperature=0.7,
        max_tokens=450,
    )
    raw = (resp.choices[0].message.content or "").strip()
    # Strip markdown code fences if the model wraps JSON in ```json ... ```
    raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.IGNORECASE).strip()

    try:
        data = json.loads(raw)
        if not all(k in data for k in ("question", "choices", "answer", "explanation")):
            return None
        data["topic"] = topic
        return data
    except json.JSONDecodeError:
        return None


async def _is_trivia_on_cooldown(channel: nextcord.TextChannel, hours: int = 20) -> bool:
    state = _load_trivia_state()
    now = datetime.now(timezone.utc)
    for entry in state.values():
        if entry.get("channel_id") != channel.id:
            continue
        try:
            created_at = datetime.fromisoformat(entry["created_at"])
            if (now - created_at).total_seconds() < hours * 3600:
                return True
        except Exception:
            continue
    return False


async def post_daily_trivia(channel: nextcord.TextChannel, custom_topic: str | None = None) -> str | None:
    data = await generate_daily_trivia(custom_topic)
    if not data:
        return None

    choices_text = "\n".join(f"**{k}.** {v}" for k, v in data["choices"].items())
    embed = nextcord.Embed(
        description=(
            f"# Cosmic Trivia! <a:zspell:1581163682770059324>\n\n"
            f"{data['question']}\n\n{choices_text}"
        ),
        color=0xff14ef,
    )
    embed.set_author(name="Thibby's Temple | Gaia's Haven 🪷")
    embed.set_footer(text=f"Topic: {data['topic'].title()}")

    msg = await channel.send(embed=embed)

    state = _load_trivia_state()
    state[str(msg.id)] = {
        "channel_id": channel.id,
        "topic": data["topic"],
        "answer": data["answer"].upper().strip(),
        "explanation": data["explanation"],
        "created_at": datetime.now(timezone.utc).isoformat(),
        "answered": {},
        "revealed": False,
    }
    _save_trivia_state(state)

    view = TriviaView(msg.id, data["answer"], data["explanation"], data["topic"])
    await msg.edit(view=view)
    return data["topic"]


@bot.event
async def on_message(message):
    global last_ai_reply_time
    await bot.process_commands(message)
    if message.author == bot.user or message.content.startswith("!"):
        return
        
    if message.channel.id == TICKET_CHANNEL_ID:
        await repost_ticket_panel(message.channel)
        return 
   
    is_from_tammy = message.author.id == TAMMY_ID

    if is_from_tammy:
      sender_note = (
          "You are replying directly to your older sister Tammy the Turtle. You are her little brother."
      )
    else:
      sender_note = (
          f"You are replying to {message.author.display_name} (a Haven member)."
      )
    
    replied_context = ""
    if message.reference and message.reference.message_id:
        try:
            ref_msg = message.reference.resolved or await message.channel.fetch_message(message.reference.message_id)
            if ref_msg:
                replied_context = f"Replying to {ref_msg.author.display_name}: {ref_msg.content[:200]}"
        except Exception:
            pass

    full_context = f"{sender_note}\n{replied_context}".strip()

    lower = message.content.lower()
    mentioned = bot.user in message.mentions
    if mentioned or any(w in lower for w in ("thibby", "thibodeaux", "meditation", "dream", "intuition", "sleep", "meditate", "spiritual", "chakra", "avatar")):
        try:
            await message.add_reaction(random.choice(["<a:zprp:1581458561945436211>", "🌌", "🪷", "<:avakitty:1581151626117259296>", "<a:zspell:1581163682770059324>", "<a:zvision:1581164020122128545>", "<a:zportal:1584901915047759882>", "<a:zorb:1584902191037288489>", "<a:zglxy:1584901869556334653>", "<a:zynyng:1584905775367856199>", "<a:zpotion:1584906059431149609>", "<:trappedthib:1573510206506406049>", "<:bbythib:1567141373524844564>"]))
        except Exception as e:
            print(f"Failed to add reaction: {e}")
    now_ts = asyncio.get_running_loop().time()
    
    triggers = ("thibby", "avatar", "aśe", "chakra", "dream", "spiritual")
    if (mentioned or any(w in lower for w in triggers)) and (now_ts - last_ai_reply_time > 2):
        if is_from_tammy:
            tracker = sibling_chat_tracker.get(message.channel.id, {"count": 0, "ts": 0.0})
            if now_ts - tracker["ts"] > 120:
                tracker = {"count": 0, "ts": now_ts}
            if tracker["count"] >= 2:
                return
            tracker["count"] += 1
            tracker["ts"] = now_ts
            sibling_chat_tracker[message.channel.id] = tracker
        else:
            sibling_chat_tracker.pop(message.channel.id, None)

        last_ai_reply_time = now_ts
        reply = await generate_free_reply(message.content, channel=message.channel, context=full_context)
        if reply:
            await message.channel.send(reply)

TICKET_DRAWS_PATH = os.path.join(DATA_DIR, "thibby_ticket_draws.json")
COOLDOWN_SEC = 24 * 60 * 60

def load_ticket_draws() -> dict:
    try:
        with open(TICKET_DRAWS_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def save_ticket_draws(data: dict) -> None:
    try:
        with open(TICKET_DRAWS_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f)
    except Exception as e:
        print(f"Ticket draw save skipped: {e}")
        
daily_ticket_draws: dict[str, dict] = load_ticket_draws()

class DrawTicketView(nextcord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @nextcord.ui.button(
        label="Summon",
        style=nextcord.ButtonStyle.blurple,
        emoji=nextcord.PartialEmoji.from_str("<a:zball:1588394621556367512>"),
        custom_id="thibby:draw_ticket",  # required for persistence across restarts
    )
    async def draw_ticket_btn(self, button: nextcord.ui.Button, interaction: nextcord.Interaction):
        guild = interaction.guild
        if not guild:
            return

        now = time.time()
        key = f"{guild.id}:{interaction.user.id}"
        record = daily_ticket_draws.get(key)

        # Already drew within the last 24 hours -> remind them + show live unlock countdown
        if record and (now - record.get("ts", 0)) < COOLDOWN_SEC:
            target = guild.get_member(record["target_id"])
            target_text = target.mention if target else f"<@{record['target_id']}>"
            next_pull_ts = int(record["ts"] + COOLDOWN_SEC)
            await interaction.response.send_message(
                f"<a:zorb:1584902191037288489> You summoned {target_text} for today, seeker.",
                ephemeral=True,
            )
            return

        # Exclude bots and the person clicking
        candidates = [
            m for m in guild.members
            if not m.bot and m.id != interaction.user.id
        ]
        if not candidates:
            await interaction.response.send_message(
                "🧿 The pond is still, seeker. I could not find another member to draw right now.",
                ephemeral=True,
            )
            return

        last_target_id = record.get("target_id") if record else None
        if len(candidates) > 1 and last_target_id is not None:
            candidates = [m for m in candidates if m.id != last_target_id]
        lucky = random.choice(candidates)
        daily_ticket_draws[key] = {"ts": now, "target_id": lucky.id}
        save_ticket_draws(daily_ticket_draws)

        await interaction.response.send_message(
            f"<a:zprp:1581458561945436211> Your ticket for today is **{lucky.mention}**.\n",
            ephemeral=True,
        )


async def repost_ticket_panel(channel):
    global last_ticket_panel_msg, last_ticket_repost_ts
    now = time.monotonic()
    if now - last_ticket_repost_ts < 60:
        return
    last_ticket_repost_ts = now
    old_msg = last_ticket_panel_msg
    embed = nextcord.Embed(
        description=(
            "## Summon Your Ticket <a:zball:1588394621556367512>\n"
            "Press the button below to hold a friend in the Haven. Send them love, prayers, or good intentions today. <3"
        ),
        color=0x5e11f7,
    )
    embed.set_footer(text="Gaia's Haven 🪷 • Cosmic Ticket Draw")
    try:
        last_ticket_panel_msg = await channel.send(embed=embed, view=DrawTicketView())
        if old_msg:
            await delete_msg_safe(old_msg)
    except Exception as e:
        print(f"Ticket panel repost error: {e}")


@tasks.loop(minutes=15)
async def trivia_reveal_loop():
    state = _load_trivia_state()
    now = datetime.now(timezone.utc)
    changed = False

    for msg_id, entry in state.items():
        if entry.get("revealed"):
            continue
        created_at = datetime.fromisoformat(entry["created_at"])
        if (now - created_at).total_seconds() < 24 * 3600:
            continue

        try:
            channel = bot.get_channel(entry["channel_id"]) or await bot.fetch_channel(entry["channel_id"])
            msg = await channel.fetch_message(int(msg_id))
            embed = msg.embeds[0]

            winners = [
                v["name"]
                for v in entry.get("answered", {}).values()
                if v["choice"] == entry["answer"]
            ]
            winner_line = ", ".join(winners) if winners else "No one aligned with it this time"

            embed.description = (
                f"{embed.description}\n\n"
                f"**Answer:** __{entry['answer']}__\n"
                f"**Insight:** {entry['explanation']}\n"
                f"**Aligned with truth:** {winner_line}"
            )
            await msg.edit(embed=embed, view=None)
            entry["revealed"] = True
            changed = True
        except Exception:
            continue

    if changed:
        _save_trivia_state(state)


@tasks.loop(hours=3)
async def daily_trivia_loop():
    if not ACTIVE_TRIVIA_CHANNEL_ID:
        return
    channel = bot.get_channel(ACTIVE_TRIVIA_CHANNEL_ID) or await bot.fetch_channel(ACTIVE_TRIVIA_CHANNEL_ID)
    if await _is_trivia_on_cooldown(channel, hours=2.5):
        return
    await post_daily_trivia(channel)


@trivia_reveal_loop.before_loop
@daily_trivia_loop.before_loop
async def _wait_for_bot_ready():
    await bot.wait_until_ready()

@bot.event
async def on_voice_state_update(member: nextcord.Member, before: nextcord.VoiceState, after: nextcord.VoiceState):
    if member.bot or not after.channel or after.channel.id != VOICE_CHANNEL_ID:
        return
    if before.channel and before.channel.id == VOICE_CHANNEL_ID:
        return
    if waiting_session_end_ts is None:
        return

    # Wait 7 seconds so Discord's join chime / settling finishes first
    await asyncio.sleep(7)

    # Re-check after the pause: still in the waiting window, still in the VC, and bot isn't already speaking
    if waiting_session_end_ts is None:
        return
    if not member.voice or not member.voice.channel or member.voice.channel.id != VOICE_CHANNEL_ID:
        return

    vc = member.guild.voice_client
    if not vc or not vc.is_connected() or vc.is_playing():
        return

    mins_left = max(1, int((waiting_session_end_ts - time.time()) // 60) + 1)
    await speak_in_vc(
        vc,
        f"Welcome, {member.display_name}. Our meditation begins in {mins_left} minute{'s' if mins_left != 1 else ''}.",
    )

@bot.event
async def on_ready():
    print(f"{bot.user.name} is conscious!")
    bot.loop.create_task(daily_affirmations_scheduler())
    bot.loop.create_task(random_minimeditation())
    bot.add_view(DrawTicketView())
    for msg_id, entry in _load_trivia_state().items():
        if not entry.get("revealed"):
            bot.add_view(
                TriviaView(int(msg_id), entry["answer"], entry["explanation"], entry["topic"])
            )
    if not trivia_reveal_loop.is_running():
        trivia_reveal_loop.start()
    if not daily_trivia_loop.is_running():
        daily_trivia_loop.start()


bot.run(TOKEN)