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
  基于 <a href="https://github.com/yt-dlp/yt-dlp">yt-dlp</a> 开发的轻量级 Home Assistant <strong>YouTube Media Source（媒体源）</strong> 自定义集成，专为在家庭智能音箱（Sonos、HomePod、Chromecast、DLNA 等）上稳定收听 YouTube 音频而设计。
</p>

---

## 📸 效果预览

<p align="center">
  <img src="docs/screenshot.png" alt="YouTube Player 在 Home Assistant 媒体浏览器中的使用截图" width="900">
</p>

---

## ✨ 核心特性

- **纯音频提取**：基于 `yt-dlp` 直接提取高质量 `m4a`（AAC）或 `opus` 音频流，无需下载完整视频文件。
- **本地安全流代理**：通过 Home Assistant 本地接口（`/api/ytube_player/stream/{video_id}`）提供带完整 `Content-Length` 与 `Accept-Ranges: bytes` 的标准无鉴权音频流，彻底解决音箱无法带 Cookie/Header 访问 YouTube CDN 报 403 或探测超时的问题。
- **自动缓存容量控制**：本地最多缓存最近播放的 **20** 首音频，超出后自动按最近最少使用（LRU）淘汰最旧文件，避免占用过多 HA 存储空间。
- **媒体浏览器搜索与首页历史**：在 Home Assistant「媒体」页面直接搜索 YouTube 并点击播放；播放过的条目会自动保存到首页历史列表（最多 20 条，重启不丢失），方便随时重播。
- **直搜即播**：支持在自动化、脚本或语音助手中直接通过关键词播放首条匹配音频（例如 `media-source://ytube_player/search?q=周杰伦`）。
- **免登录开箱即用**：绝大多数公开内容无需登录或配置 Cookies 即可使用；仅在需要时于「选项」中补充配置。

---

## 📦 安装方法

### 方法一：通过 HACS 安装（推荐）

点击下方按钮即可直接在你的 Home Assistant HACS 中打开本仓库：

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=shenwii&repository=ytube-player&category=integration)

或手动添加自定义存储库：
1. 打开 **HACS** -> **Integrations（集成）** -> 右上角 `⋮` 菜单 -> **Custom repositories（自定义存储库）**。
2. 填入仓库地址 `https://github.com/shenwii/ytube-player`，类别选择 **Integration**。
3. 找到 **YouTube Player** 点击 **下载（Download）**，完成后**重启 Home Assistant**。

### 方法二：手动安装

1. 下载本仓库，将 `custom_components/ytube_player` 目录复制到 Home Assistant 配置目录：
   ```text
   /config/custom_components/ytube_player/
   ```
2. 重启 Home Assistant。

---

## ⚙️ 配置说明

点击下方按钮快速添加，或进入 **设置** -> **设备与服务** -> **添加集成** -> 搜索 **`YouTube Player`**：

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=ytube_player)

直接点击 **提交** 即可完成安装，常规使用**无需登录或填写 Cookies**。

### 集成选项（Options）

安装后可随时在 **设置** -> **设备与服务** -> **YouTube Player** -> **配置** 中修改（即时生效，无需重启）：

| 选项 | 默认值 | 说明 |
| --- | --- | --- |
| `cookies` | *（空）* | 可选 YouTube Cookies（支持 Netscape 多行文本或原始 `Cookie:` 请求头），仅用于绕过 IP 人机验证或播放会员/年龄限制内容。 |
| `max_search_results` | `10` | 每次搜索返回的最大结果数（`1`–`50`）。 |
| `audio_format` | `ba[ext=m4a][protocol=https]/ba[ext=m4a]/ba[protocol=https]/ba/b` | 自定义 `yt-dlp` 音频格式选择器。 |

---

## 🎵 使用指南

### 1. 在媒体浏览器（Media Browser）中使用
1. 打开 Home Assistant 左侧侧边栏的 **媒体（Media）** -> 点击 **YouTube**。
2. 点击右上角 **搜索图标** 查找歌曲、播客或白噪音，或直接从首页的最近播放历史中点击条目。
3. 在右下角选择目标音箱设备，点击条目即可开始播放。

### 2. 在自动化或脚本中使用（`media_player.play_media`）

#### 根据关键词直搜即播（自动播放首个可播结果）
```yaml
action: media_player.play_media
target:
  entity_id: media_player.living_room_speaker
data:
  media_content_id: "media-source://ytube_player/search?q=周杰伦 晴天"
  media_content_type: music
```

也支持路径写法：
```yaml
action: media_player.play_media
target:
  entity_id: media_player.living_room_speaker
data:
  media_content_id: "media-source://ytube_player/search/Lofi Hip Hop"
  media_content_type: music
```

#### 通过 YouTube 视频 ID 或完整网址播放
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

### 3. 在 MCP / AI 助手中使用

由于本插件属于 `MediaSource`（媒体源）而非 `media_player` 实体，Home Assistant 原生的 `media_player.search_media` 或内置语音搜索不会自动查到本插件：

- **通过 `media_player.play_media` 直搜即播（推荐）**：
  只要你的 MCP / AI 助手支持调用 `media_player.play_media`，直接让它对目标音箱传入 `media_content_id: "media-source://ytube_player/search?q=搜索关键词"`、`media_content_type: "music"` 即可。
- **通过 HA 脚本暴露给受限 MCP / Assist**：
  如果你的 MCP 工具集无法直接构造自定义 `media-source://` 参数，可以在 Home Assistant 中新建一个调用上述 `media_player.play_media` 的脚本并暴露给 Assist/MCP。
  *（如支持 `media_player.browse_media`，也可传入 `media_content_id: "media-source://ytube_player/search?q=搜索关键词"` 获取搜索结果列表。）*

---

## ⚠️ 使用限制与定位说明

> [!NOTE]
> - **先下载后播放的缓冲等待**：为兼容 Sonos、HomePod、DLNA 等音箱对 `Content-Length` 与 `Accept-Ranges` 的要求，未缓存的新条目需要先完成下载后再起播（首次等待取决于网速与音频时长；已缓存条目可秒播）。
> - **不支持直播流与 24 小时电台**：正在进行的直播、24 小时电台流及待播预告无法作为完整文件缓存，**搜索结果中已自动排除此类条目**（已结束转为点播的回放仍可播放）。
> - **不支持播放列表（Playlist）与合辑电台（Mix）**：播放列表、YouTube Mix 合辑电台及频道等非单曲条目**无法直接播放**，搜索结果已自动过滤；直搜即播也会自动跳过它们并播放首个单曲。
> - **不保证高可用性**：受限于 YouTube 自身的限速、风控、人机验证及上游接口变动等策略，本项目**不保证高可用性或 100% 稳定无故障**，只以“在家庭智能音箱上最低限度正常播放 YouTube 音频”为目标。

---

## 🍪 如何获取 YouTube Cookies *（可选 / 进阶）*

> 绝大多数用户**无需配置 Cookies**。仅当你所在的服务器 IP 触发 YouTube 人机验证，或需要播放会员/年龄限制内容时，才需按下方步骤获取并在「**选项**」中填入。

1. 在电脑浏览器（Chrome / Edge）中安装 **Get cookies.txt LOCALLY** 扩展（Firefox 可使用同类 Netscape 格式导出扩展）。
2. 打开 [YouTube](https://www.youtube.com) 并确认已登录账号。
3. 点击浏览器右上角 **Get cookies.txt LOCALLY** 图标，选择 **Export** 或 **Copy** 获取 Netscape 格式 Cookies 文本。
4. 全选复制文本，打开本集成「**选项**」粘贴到 **YouTube Cookies** 多行输入框并保存。
*（同样兼容直接粘贴浏览器请求头中的 `Cookie:` 字符串。）*

---

## 📄 开源许可

本项目遵循 [GPL-3.0](LICENSE) 开源许可协议。
