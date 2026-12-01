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
  <a href="https://github.com/yt-dlp/yt-dlp">yt-dlp</a> をベースにした軽量 Home Assistant 向け <strong>YouTube Media Source（メディアソース）</strong> カスタムインテグレーションです。Sonos・HomePod・Chromecast・DLNA スピーカーなどの自宅スピーカーで YouTube 音声を手軽に再生できます。
</p>

---

## 📸 スクリーンショット

<p align="center">
  <img src="docs/screenshot.png" alt="Home Assistant メディアブラウザでの YouTube Player 利用画面" width="900">
</p>

---

## ✨ 主な機能

- **高音質音声抽出**：`yt-dlp` により動画全体ではなく音声ストリーム（`m4a` / `opus`）のみを抽出。
- **ローカルセキュアプロキシ**：Home Assistant 側で一時キャッシュし、`/api/ytube_player/stream/{video_id}` 経由で `Content-Length` と `Accept-Ranges: bytes` 付きで配信。スピーカーが YouTube CDN から 403 で拒否される問題やタイムアウトを防ぎます。
- **自動キャッシュ整理（上限 20 件）**：最近再生した最大 **20** 曲のみローカルに保持し、上限を超えると最も古く使われていないファイル（LRU）から自動削除します。
- **メディアブラウザ検索＆再生履歴**：Home Assistant の「メディア」画面から検索してすぐ再生でき、再生した曲は YouTube ルート画面に履歴（最大 20 件・再起動後も保持）として表示されます。
- **検索即再生**：オートメーションやスクリプト、音声アシスタントからキーワード指定で最初のヒット曲を即座に再生（例：`media-source://ytube_player/search?q=YOASOBI`）。
- **ログイン不要ですぐ使える**：通常の公開動画はクッキーなしでそのまま利用可能。必要な場合のみ後から「オプション」で設定できます。

---

## 📦 インストール

### 方法 1: HACS 経由（推奨）

下のボタンをクリックすると、Home Assistant の HACS 画面で直接リポジトリを追加できます：

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=shenwii&repository=ytube-player&category=integration)

手動で追加する場合：
1. **HACS** -> **Integrations** -> 右上の `⋮` メニュー -> **Custom repositories（カスタムリポジトリ）** を開きます。
2. URL に `https://github.com/shenwii/ytube-player`、カテゴリに **Integration** を選択して追加します。
3. **YouTube Player** を検索して **ダウンロード** し、**Home Assistant を再起動**します。

### 方法 2: 手動インストール

1. 本リポジトリの `custom_components/ytube_player` フォルダを Home Assistant の設定ディレクトリ配下にコピーします：
   ```text
   /config/custom_components/ytube_player/
   ```
2. Home Assistant を再起動します。

---

## ⚙️ 設定

下のボタンから追加するか、**設定** -> **デバイスとサービス** -> **統合を追加** -> **`YouTube Player`** を選択します：

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=ytube_player)

**送信**をクリックするだけで完了です。通常の再生には**ログインやクッキー設定は不要**です。

### オプション設定

**設定** -> **デバイスとサービス** -> **YouTube Player** -> **設定** からいつでも変更できます（再起動不要）：

| オプション | デフォルト値 | 説明 |
| --- | --- | --- |
| `cookies` | *（空）* | 任意の YouTube クッキー（Netscape 形式または `Cookie:` ヘッダー文字列）。ボット判定回避や年齢制限・メンバー限定動画用。 |
| `max_search_results` | `10` | 検索時に返す最大件数（`1`–`50`）。 |
| `audio_format` | `ba[ext=m4a][protocol=https]/ba[ext=m4a]/ba[protocol=https]/ba/b` | `yt-dlp` の音声フォーマット指定。 |

---

## 🎵 使い方

### 1. メディアブラウザでの操作
1. サイドバーの **メディア** -> **YouTube** を開きます。
2. 右上の **検索アイコン** で曲や番組を検索するか、YouTube トップ画面の再生履歴から選択します。
3. 右下のターゲットスピーカーを選び、トラックをタップして再生します。

### 2. オートメーション・スクリプト（`media_player.play_media`）

#### キーワードで最初の再生可能動画を自動再生
```yaml
action: media_player.play_media
target:
  entity_id: media_player.living_room_speaker
data:
  media_content_id: "media-source://ytube_player/search?q=YOASOBI アイドル"
  media_content_type: music
```

パス形式も利用可能です：
```yaml
action: media_player.play_media
target:
  entity_id: media_player.living_room_speaker
data:
  media_content_id: "media-source://ytube_player/search/Lofi Hip Hop"
  media_content_type: music
```

#### 動画 ID または URL で再生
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

### 3. MCP・AI エージェントでの利用

本インテグレーションは `media_player` エンティティではなく `MediaSource` のため、標準の `media_player.search_media` や音声インテントからは自動検索されません：

- **`media_player.play_media` による検索即再生（推奨）**：
  MCP や AI エージェントから `media_player.play_media` を呼び出せる場合は、`media_content_id` に `"media-source://ytube_player/search?q=検索キーワード"`、`media_content_type` に `"music"` を指定してください。
- **ツール制限のある MCP / Assist の場合**：
  任意の `media-source://` 文字列を渡しにくい場合は、上記 `media_player.play_media` を呼ぶ Home Assistant スクリプトを作成して Assist / MCP に公開してください。
  *（`media_player.browse_media` に `media_content_id: "media-source://ytube_player/search?q=検索キーワード"` を渡して結果一覧を取得することもできます。）*

---

## ⚠️ 制限事項と位置づけ

> [!NOTE]
> - **ダウンロード後の再生による待ち時間**：Sonos・HomePod・DLNA などのスピーカーが要求する `Content-Length` と `Accept-Ranges` を満たすため、未キャッシュの曲はダウンロード完了後に再生が始まります（初回待ち時間は回線速度と動画の長さに依存し、キャッシュ済みの曲は即座に再生されます）。
> - **ライブ配信・24時間ラジオには非対応**：ライブ配信・24時間ラジオ・公開予定のプレミア配信は有限ファイルとしてキャッシュできないため、**検索結果から自動的に除外されます**（終了済みのアーカイブ動画は再生可能です）。
> - **プレイリスト・YouTube ミックスには非対応**：プレイリスト・YouTube ミックス・チャンネルは**再生対象外**として検索結果からフィルタリングされ、検索即再生でも自動でスキップされます。
> - **高可用性の保証なし**：YouTube 側の帯域制限・ボット対策・仕様変更の影響を受けるため、本プロジェクトは**高可用性（SLA）を保証するものではありません**。自宅スピーカーで YouTube 音声を最低限再生できることを目的としたベストエフォート実装です。

---

## 🍪 YouTube クッキーの取得方法 *（任意 / 上級者向け）*

> ほとんどのユーザーは**クッキー設定不要**です。サーバー IP がボット判定された場合や、年齢制限・メンバー限定動画を再生したい場合のみ「**オプション**」に設定してください。

1. PC ブラウザ（Chrome / Edge）に拡張機能 **Get cookies.txt LOCALLY** をインストールします（Firefox は同等の Netscape 形式出力拡張を使用）。
2. [YouTube](https://www.youtube.com) を開き、ログインした状態にします。
3. 拡張アイコンをクリックし、**Export** または **Copy** で Netscape 形式のテキストを取得します。
4. テキスト全体をコピーし、本インテグレーションの「**オプション**」にある **YouTube クッキー** 欄へ貼り付けて保存します。
*（ブラウザの `Cookie:` リクエストヘッダー文字列の貼り付けにも対応しています。）*

---

## 📄 ライセンス

本プロジェクトは [GPL-3.0 ライセンス](LICENSE) の元で公開されています。
