<p align="center">
  <img src="custom_components/ytube_player/brand/logo.png" alt="YouTube Player Logo" width="460">
</p>

<h1 align="center">YouTube Player for Home Assistant</h1>

<p align="center">
  <a href="https://github.com/hacs/integration"><img src="https://img.shields.io/badge/HACS-Custom-41BDF5.svg?style=for-the-badge" alt="HACS Custom"></a>
  <a href="https://github.com/shenwii/ytube-player/releases"><img src="https://img.shields.io/github/v/release/shenwii/ytube-player?style=for-the-badge" alt="GitHub Release"></a>
  <a href="https://www.home-assistant.io/"><img src="https://img.shields.io/badge/Home%20Assistant-2024.1.0%2B-41BDF5.svg?style=for-the-badge&logo=home-assistant" alt="Home Assistant"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/shenwii/ytube-player?style=for-the-badge" alt="License"></a>
</p>

<p align="center">
  <a href="README.md">English</a> | <a href="README_zh.md">中文</a> | <a href="README_ja.md">日本語</a>
</p>

<p align="center">
  A lightweight Home Assistant <strong>YouTube Media Source</strong> integration powered by <a href="https://github.com/yt-dlp/yt-dlp">yt-dlp</a>, built for playing YouTube audio cleanly on home smart speakers (Sonos, HomePod, Chromecast, DLNA, etc.).
</p>

---

## 📸 Preview

<p align="center">
  <img src="docs/screenshot.png" alt="YouTube Player in Home Assistant Media Browser" width="900">
</p>

---

## ✨ Features

- **Pure Audio Extraction**: Uses `yt-dlp` to extract audio-only streams (`m4a` / `opus`) without downloading or transcoding full video files.
- **Local Secure Stream Proxy**: Caches audio locally in Home Assistant and serves it via `/api/ytube_player/stream/{video_id}` with full `Content-Length` and `Accept-Ranges: bytes` support—eliminating 403 CDN errors and playback timeouts on Sonos, HomePod, and DLNA speakers.
- **Automatic Cache Pruning**: Keeps up to **20** most recently played audio files locally and automatically evicts the least recently played items so Home Assistant storage never grows unbounded.
- **Media Browser Search & Playback History**: Search YouTube directly inside Home Assistant's **Media** panel; played tracks are persisted to the YouTube root page as recent playback history (up to 20 items) for quick replay.
- **Instant Search & Play**: Trigger playback directly from automations, scripts, or voice assistants using keywords (`media-source://ytube_player/search?q=Song Name`).
- **Zero-Config Ready**: Works out of the box with no YouTube login required. Optional cookies can be added later in **Options** if needed.

---

## 📦 Installation

### Option 1: HACS (Recommended)

Click the button below to add this repository directly to HACS:

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=shenwii&repository=ytube-player&category=integration)

Or add it manually in HACS:
1. Open **HACS** -> **Integrations** -> top-right `⋮` menu -> **Custom repositories**.
2. Add `https://github.com/shenwii/ytube-player` with category **Integration**.
3. Find **YouTube Player**, click **Download**, and **restart Home Assistant**.

### Option 2: Manual Installation

1. Download or clone this repository and copy `custom_components/ytube_player` into your Home Assistant config directory:
   ```text
   /config/custom_components/ytube_player/
   ```
2. Restart Home Assistant.

---

## ⚙️ Configuration

Click below to add the integration, or go to **Settings** -> **Devices & Services** -> **Add Integration** -> **`YouTube Player`**:

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=ytube_player)

Click **Submit** to finish setup—**no login or cookies are required** for normal playback.

### Integration Options

Available anytime under **Settings** -> **Devices & Services** -> **YouTube Player** -> **Configure** (no restart required):

| Option | Default | Description |
| --- | --- | --- |
| `cookies` | *(empty)* | Optional YouTube cookies (Netscape text or raw `Cookie:` string) for IP bot checks or restricted/member content. |
| `max_search_results` | `10` | Maximum number of search results returned (`1`–`50`). |
| `audio_format` | `ba[ext=m4a][protocol=https]/ba[ext=m4a]/ba[protocol=https]/ba/b` | Custom `yt-dlp` audio format selector. |

---

## 🎵 Usage

### 1. Media Browser UI
1. Open **Media** in the Home Assistant sidebar and select **YouTube**.
2. Use the top-right **Search** icon to find songs, podcasts, or ambient audio, or pick directly from your recent playback history on the YouTube home page.
3. Choose your target smart speaker in the bottom-right corner and click any track to play.

### 2. Automations & Scripts (`media_player.play_media`)

#### Search by keyword and play the first playable match
```yaml
action: media_player.play_media
target:
  entity_id: media_player.living_room_speaker
data:
  media_content_id: "media-source://ytube_player/search?q=Lofi Hip Hop"
  media_content_type: music
```

Path syntax is also supported:
```yaml
action: media_player.play_media
target:
  entity_id: media_player.living_room_speaker
data:
  media_content_id: "media-source://ytube_player/search/Lofi Hip Hop"
  media_content_type: music
```

#### Play by Video ID or Full URL
```yaml
action: media_player.play_media
target:
  entity_id: media_player.living_room_speaker
data:
  media_content_id: "media-source://ytube_player/dQw4w9WgXcQ"
  media_content_type: music
```

```yaml
action: media_player.play_media
target:
  entity_id: media_player.living_room_speaker
data:
  media_content_id: "media-source://ytube_player/https://www.youtube.com/watch?v=dQw4w9WgXcQ"
  media_content_type: music
```

### 3. Using with MCP / AI Agents

Because `ytube_player` is a `MediaSource` integration (not a `media_player` entity), standard `media_player.search_media` or built-in voice intents will not query it automatically:

- **Direct Search & Play via `media_player.play_media` (Recommended)**:
  Have your MCP client or AI agent call `media_player.play_media` on the target speaker with `media_content_id: "media-source://ytube_player/search?q=<keywords>"` and `media_content_type: "music"`.
- **Assist / Restricted MCP Toolsets**:
  If your MCP setup cannot construct custom `media-source://` parameters directly, create a Home Assistant Script calling `media_player.play_media` with `"media-source://ytube_player/search?q={{ query }}"` and expose that script to Assist/MCP.
  *(If `media_player.browse_media` is available, `media_content_id: "media-source://ytube_player/search?q=<keywords>"` also returns playable search results.)*

---

## ⚠️ Limitations & Scope

> [!NOTE]
> - **Download-Before-Play Buffering Delay**: To ensure `Content-Length` and `Accept-Ranges` compatibility with speakers like Sonos, HomePod, and DLNA, uncached tracks are downloaded locally before playback starts. Initial startup time depends on your network speed and audio duration; cached tracks replay immediately.
> - **No Live Streams or 24/7 Radios**: Ongoing live streams, 24/7 radio broadcasts, and upcoming premieres cannot be downloaded as finite files and are **automatically excluded from search results** (ended livestream VODs are supported).
> - **No Playlists or YouTube Mixes**: Playlists, YouTube Mix/Radio collections, and channels are **not supported** and are automatically filtered out from search results. Instant search & play (`search?q=...`) skips them and plays the first playable single track.
> - **Best-Effort Availability**: Due to YouTube's rate limiting, anti-bot measures, and upstream changes, this project **does not guarantee high availability or SLA**—it aims solely to provide minimal, working playback of YouTube audio at home.

---

## 🍪 Obtaining YouTube Cookies *(Optional / Advanced)*

> Most users do **not** need cookies. Only configure this in **Options** if your server IP hits YouTube bot verification or you need age-restricted / membership-only audio.

1. Install the **Get cookies.txt LOCALLY** browser extension (Chrome / Edge, or an equivalent Netscape exporter for Firefox).
2. Open [YouTube](https://www.youtube.com) and make sure you are logged in.
3. Click the **Get cookies.txt LOCALLY** icon and choose **Export** (or **Copy**) for Netscape-formatted cookies.
4. Paste the entire exported text into **YouTube Cookies** under the integration's **Options** menu.
*(Raw browser `Cookie:` header strings such as `SEARCH_SAMESITE=...;` are also supported.)*

---

## 📄 License

This project is licensed under the [GPL-3.0 License](LICENSE).
