import discord
from discord.ext import commands  # Always use commands.Bot for compatibility
import os
import re


# ============ CONFIGURATION ============
DISCORD_BOT_TOKEN = "make your bot on https://discord.com/developers"  # Your bot token
CHANNEL_ID_TO_WATCH = copy your channel the boot looks at for apov apps  # Your channel ID
WHITELIST_FILE_PATH = r"where your whitelist.txt is located"


# ============ BOT SETUP ============
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# ============ PARSERS ============
STEAM64_RE = re.compile(r"\b7656\d{13}\b")  # 17-digit Steam64 that starts with 7656


def extract_steam64(text: str) -> str | None:
    """Find first valid Steam64 ID in the text."""
    if not text:
        return None
    m = STEAM64_RE.search(text)
    return m.group(0) if m else None


def extract_appy_username(text: str) -> str | None:
    """
    Extracts the Appy submission stats username line:
    Username: yugoshi.
    """
    if not text:
        return None

    for line in text.splitlines():
        line_stripped = line.strip()
        if line_stripped.lower().startswith("username:"):
            username = line_stripped.split(":", 1)[1].strip()
            # Cleanup for file comment usage
            username = username.replace("`", "").strip()
            username = username.lstrip("@").strip()
            return username or None

    return None


def build_search_text(message: discord.Message) -> str:
    """
    Combine message.content + all embed content into one searchable blob.
    We include: embed title/description + each field name/value + footer text.
    """
    parts = []

    if message.content:
        parts.append(message.content)

    for embed in message.embeds:
        if embed.title:
            parts.append(embed.title)
        if embed.description:
            parts.append(embed.description)

        for field in embed.fields:
            if field.name:
                parts.append(field.name)
            if field.value:
                parts.append(field.value)

        # Footer can sometimes contain useful info in some configs
        if embed.footer and getattr(embed.footer, "text", None):
            parts.append(embed.footer.text)

    return "\n".join(parts)


# ============ MAIN BOT LOGIC ============
@bot.event
async def on_ready():
    print(f"[INFO] Bot logged in as {bot.user}")
    print(f"[INFO] Monitoring channel ID: {CHANNEL_ID_TO_WATCH}")
    print(f"[INFO] Whitelist file: {WHITELIST_FILE_PATH}")
    print("[INFO] Bot is ready and waiting for approval messages...")


@bot.event
async def on_message(message: discord.Message):
    # Always allow commands to run everywhere
    await bot.process_commands(message)

    # Ignore non-target channels
    if message.channel.id != CHANNEL_ID_TO_WATCH:
        return

    # Ignore self
    if message.author == bot.user:
        return

    print(f"\n[DEBUG] Message from {message.author} (Bot: {message.author.bot})")

    search_blob = build_search_text(message)
    search_blob_lower = search_blob.lower()

    # Detect Appy acceptance
    if "submission has been accepted" not in search_blob_lower:
        return

    print("[INFO] Detected approval message.")

    steam_id = extract_steam64(search_blob)
    app_username = extract_appy_username(search_blob)

    print(f"[DEBUG] Extracted SteamID: {steam_id}")
    print(f"[DEBUG] Extracted Username: {app_username}")

    if not steam_id:
        print("[WARNING] Could not extract SteamID.")
        await message.add_reaction("❌")
        await message.channel.send("⚠️ Could not extract SteamID. Please add manually.")
        return

    if not app_username:
        app_username = "unknown"

    whitelist_line = f"{steam_id} //{app_username}"

    try:
        if not os.path.exists(WHITELIST_FILE_PATH):
            print("[ERROR] Whitelist file not found!")
            await message.channel.send("⚠️ Whitelist file not found!")
            return

        # Read existing lines and check duplicates by SteamID (works even with //comment)
        with open(WHITELIST_FILE_PATH, "r", encoding="utf-8", errors="ignore") as f:
            existing = f.read()

        if steam_id in existing:
            print(f"[INFO] SteamID {steam_id} already exists.")
            await message.add_reaction("⚠️")
            return

        # Append to whitelist
        with open(WHITELIST_FILE_PATH, "a", encoding="utf-8") as f:
            # Ensure newline before append
            if not existing.endswith("\n"):
                f.write("\n")
            f.write(whitelist_line + "\n")

        print(f"[SUCCESS] Added: {whitelist_line}")
        await message.add_reaction("✅")
        await message.channel.send(f"✅ Added `{steam_id}` as `//{app_username}` to whitelist.")

    except Exception as e:
        print(f"[ERROR] Failed: {e}")
        await message.channel.send(f"⚠️ Error: {e}")


# ============ RUN THE BOT ============
if __name__ == "__main__":
    if not DISCORD_BOT_TOKEN:
        print("[ERROR] DISCORD_BOT_TOKEN env var not set.")
        print("Set it first, e.g. (Windows PowerShell):")
        print('  $env:DISCORD_BOT_TOKEN="YOUR_TOKEN_HERE"')
        raise SystemExit(1)

    print("[INFO] Starting Whitelist Bot...")
    bot.run(DISCORD_BOT_TOKEN)