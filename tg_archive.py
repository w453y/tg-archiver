import os
import json
import asyncio
from telethon import TelegramClient
from telethon.errors import FloodWaitError
from tqdm import tqdm

# ========= CONFIG FROM ENV =========

api_id = int(os.environ["API_ID"])
api_hash = os.environ["API_HASH"]
channel = os.environ["CHANNEL"]

download_path = os.environ.get("DOWNLOAD_PATH", "data/files")
metadata_file = os.environ.get("METADATA_FILE", "data/metadata.json")
progress_file = os.environ.get("PROGRESS_FILE", "data/progress.json")

MAX_CONCURRENT_DOWNLOADS = int(os.environ.get("MAX_CONCURRENT_DOWNLOADS", 6))

session_path = os.environ.get("SESSION_PATH", "data/session")

# ==================================

os.makedirs(download_path, exist_ok=True)
os.makedirs(os.path.dirname(metadata_file), exist_ok=True)

# ----- Load progress -----

if os.path.exists(progress_file):
    with open(progress_file) as f:
        downloaded_ids = set(json.load(f))
else:
    downloaded_ids = set()

# ----- Load metadata -----

if os.path.exists(metadata_file):
    with open(metadata_file) as f:
        metadata = json.load(f)
else:
    metadata = []

# ==========================

async def download_message(client, message, sem):

    if not message.media or message.id in downloaded_ids:
        return

    async with sem:
        try:
            path = await message.download_media(file=download_path)

            if path:
                downloaded_ids.add(message.id)

                with open(progress_file, "w") as f:
                    json.dump(list(downloaded_ids), f)

                data = {
                    "id": message.id,
                    "date": str(message.date),
                    "file": path,
                    "text": message.text or ""
                }

                metadata.append(data)

                with open(metadata_file, "w") as f:
                    json.dump(metadata, f, indent=2)

                print("Downloaded:", path)

        except FloodWaitError as e:
            print(f"Flood wait {e.seconds}s")
            await asyncio.sleep(e.seconds)

# ==========================

async def main():

    sem = asyncio.Semaphore(MAX_CONCURRENT_DOWNLOADS)

    async with TelegramClient(session_path, api_id, api_hash) as client:

        entity = await client.get_entity(channel)

        print("Scanning messages...")

        tasks = []

        async for message in client.iter_messages(entity):

            task = asyncio.create_task(
                download_message(client, message, sem)
            )

            tasks.append(task)

        for f in tqdm(asyncio.as_completed(tasks), total=len(tasks)):
            await f

# ==========================

asyncio.run(main())
