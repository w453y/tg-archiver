# Telegram Channel Archiver

A reproducible, resumable Telegram media archiver built with Telethon and packaged as a Docker container.

This tool downloads all media from a Telegram channel, group, or Saved Messages and maintains progress so interrupted runs can resume without re downloading files. Metadata such as captions, message IDs, and timestamps are preserved.

## Features

* Downloads all media from a channel, group
* Works with public and private chats
* Resumable downloads with checkpointing
* Skips already downloaded files
* Saves message metadata including captions and timestamps
* Parallel downloads with configurable concurrency
* Session persistence across container runs

## How It Works

The archiver uses the official Telegram MTProto API via Telethon. On first run, it performs an interactive login to create a session file. Subsequent runs reuse the session and continue from the last saved progress.

All state is stored in a mounted data directory:

* Downloaded media files
* Metadata database
* Progress tracker
* Telegram session file

## Requirements

* Docker 20.10 or newer
* Telegram account
* Telegram API credentials (api_id and api_hash)
* Membership in the target channel or group

## Obtaining Telegram API Credentials

1. Visit [https://my.telegram.org](https://my.telegram.org)
2. Log in using your Telegram phone number
3. Open "API development tools"
4. Create an application
5. Copy the api_id and api_hash values

These credentials are required to access Telegram programmatically.

## Project Structure

```
.
├── tg_archive.py
├── requirements.txt
├── Dockerfile
└── data/                (created at runtime)
    ├── files/
    ├── metadata.json
    ├── progress.json
    └── session.session
```

## Build the Docker Image

Run from the project directory:

```bash
docker build -t tg-archiver .
```

## Running the Container

### First Run (Interactive Login Required)

The first execution requires entering your phone number and Telegram verification code.

```bash
docker run -it \
  -v $(pwd)/data:/data \
  -e API_ID=YOUR_API_ID \
  -e API_HASH=YOUR_API_HASH \
  -e CHANNEL="CHANNEL_IDENTIFIER" \
  tg-archiver
```

During this run:

1. Enter your phone number in international format
2. Enter the code received in Telegram
3. Enter your 2FA password if enabled

A session file will be created in the mounted data directory.

### Subsequent Runs

After authentication, the container runs non interactively:

```bash
docker run \
  -v $(pwd)/data:/data \
  -e API_ID=YOUR_API_ID \
  -e API_HASH=YOUR_API_HASH \
  -e CHANNEL="CHANNEL_IDENTIFIER" \
  tg-archiver
```

The archiver resumes from the last recorded progress.

## Channel Identifier Formats

The CHANNEL environment variable accepts several forms.

### Public Channel or Group

```
CHANNEL=mychannelusername
```

or

```
CHANNEL=https://t.me/mychannelusername
```

### Private Channel or Group (Invite Link)

```
CHANNEL=https://t.me/+InviteCode
```

### Saved Messages (Personal Cloud)

```
CHANNEL=me
```

## Configuration via Environment Variables

### Required

| Variable | Description            |
| -------- | ---------------------- |
| API_ID   | Telegram API ID        |
| API_HASH | Telegram API hash      |
| CHANNEL  | Target chat identifier |

### Optional

| Variable                 | Default             | Description               |
| ------------------------ | ------------------- | ------------------------- |
| DOWNLOAD_PATH            | /data/files         | Directory for media files |
| METADATA_FILE            | /data/metadata.json | Metadata output file      |
| PROGRESS_FILE            | /data/progress.json | Progress checkpoint file  |
| SESSION_PATH             | /data/session       | Telethon session location |
| MAX_CONCURRENT_DOWNLOADS | 6                   | Parallel download limit   |

Example with custom concurrency:

```bash
docker run \
  -v $(pwd)/data:/data \
  -e API_ID=123456 \
  -e API_HASH=abcdef123456 \
  -e CHANNEL="https://t.me/+InviteCode" \
  -e MAX_CONCURRENT_DOWNLOADS=8 \
  tg-archiver
```

## Data Persistence

All runtime data is stored in the mounted host directory.

```
data/
├── files/          Downloaded media
├── metadata.json   Message metadata
├── progress.json   Downloaded message IDs
└── session.session Telegram session file
```

Deleting the session file will force re authentication. Deleting progress.json will cause files to be downloaded again.

## Resume Behavior

If the container stops unexpectedly:

* Already downloaded files are not downloaded again
* Progress resumes from the last saved message ID
* Metadata accumulation continues
* No manual intervention required

Simply run the container again.

## Performance Tuning

Download speed is limited primarily by Telegram server throttling rather than local hardware.

Increasing concurrency may improve throughput up to a point:

```
-e MAX_CONCURRENT_DOWNLOADS=8
```

Excessively high values can trigger rate limits.

Recommended ranges:

* Mobile or low bandwidth: 2 to 4
* Typical broadband: 4 to 8
* High speed connections: 6 to 10

## Security Considerations

* Keep API credentials private
* Protect the session file as it grants account access
* Use private storage for sensitive archives

## Limitations

* Subject to Telegram rate limits and flood waits
* Requires membership in private channels
* Cannot access chats you are not part of
* Does not download voice call data or ephemeral content

## Troubleshooting

### Authentication Prompts Every Run

Ensure the data directory is mounted correctly and writable.

### Flood Wait Errors

These are normal. The script automatically pauses and resumes.

### No Media Downloaded

Verify that the target chat actually contains media and that the correct identifier is used.

### Permission Errors

Check filesystem permissions on the mounted data directory.
