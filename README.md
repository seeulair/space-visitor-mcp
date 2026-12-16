# Seeulair 訪客 MCP

[![endpoint liveness](https://github.com/seeulair/space-visitor-mcp/actions/workflows/endpoint-liveness.yml/badge.svg)](https://github.com/seeulair/space-visitor-mcp/actions/workflows/endpoint-liveness.yml)

**讓你的 AI 助理，帶你逛場域。** 用你自己的 AI 工具查 Seeulair Space 上的場域：場域概況、地點、活動行程、常見問題，也能直接問場域自己的 AI 導覽。英文名稱為 Seeulair MCP。

*English: let your own AI assistant show you around venues on Seeulair Space. Setup guide → <https://visit.seeulair.com/docs>*

| 360° 環景 | 平面圖位置 | VR 語音導覽 |
| :---: | :---: | :---: |
| <img src="assets/screenshots/view-zh.jpg" width="240" alt="手機上的地點頁：野柳女王頭的 360° 環景，標出這個地點"> | <img src="assets/screenshots/map-zh.jpg" width="240" alt="平面圖位置：紅圈與箭頭標出女王頭所在的第二區，下方列出鄰近地點"> | <img src="assets/screenshots/tour-zh.jpg" width="240" alt="VR 語音導覽播放中：鏡頭在環景裡轉動，下方是段落進度與播放鍵"> |

AI 推薦地點時會附上這種頁面的連結，手機點開就能看。圖解說明見 <https://visit.seeulair.com/docs/zh>。

> **免費、免登入、全部唯讀。** 不需要帳號、金鑰或 OAuth，接上連接網址就能用。
>
> 你只需要一個**場域網址**，例如 `https://space.seeulair.com/rrqexykw`。只有已上架的公開場域查得到；主辦設了驗票或限現場參觀的場域，在這裡查不到，**那不是這個 MCP 壞掉**。

連接網址：

```text
https://visit.seeulair.com/mcp
```

---

## 1. 設定你的 AI 工具

### 請 AI 協助設定

把下面這段貼給你的 AI 工具，再依照指引完成設定。

> 請先閱讀 <https://github.com/seeulair/space-visitor-mcp#1-設定你的-ai-工具> 這一節，確認我正在使用的 AI 工具和版本，再帶我設定 Seeulair 訪客 MCP。設定完成後，先確認能列出八個唯讀工具，再幫我查 https://space.seeulair.com/rrqexykw 這個場域在介紹什麼。

### Claude Code

```bash
claude mcp add --scope user --transport http seeulair https://visit.seeulair.com/mcp
```

> `--scope user` 是刻意加的 —— 不帶它的話，設定只綁在你**執行指令當下的資料夾**，換個資料夾開 Claude Code 就會 `/mcp` 看不到工具。這是最常見的雷。
> 已經踩到 → [`docs/troubleshooting.md`](docs/troubleshooting.md) 有一行自檢指令可以查出設定掛在哪。

### Claude（網頁版、桌面版）

**設定** › **連接器** › **新增自訂連接器**，名稱填 `Seeulair`，網址貼上連接網址。不用填任何認證欄位。

### Codex CLI

```bash
codex mcp add seeulair --url https://visit.seeulair.com/mcp
```

已新增的連線可從 `codex mcp list` 查看。

### 用外掛市集安裝（連線和逛場域 Skill 一次裝好）

這個 repo 本身就是外掛市集，市集名稱 `seeulair`，外掛名稱 `seeulair-visitor`。

- **有「新增外掛市集」畫面的 App**：來源填 `https://github.com/seeulair/space-visitor-mcp.git`，Git 參照和稀疏路徑**都留空**，新增後在市集裡安裝 `seeulair-visitor`。
- **Codex CLI**：

  ```bash
  codex plugin marketplace add seeulair/space-visitor-mcp
  codex plugin add seeulair-visitor@seeulair
  ```

- **Claude Code**：

  ```text
  /plugin marketplace add seeulair/space-visitor-mcp
  /plugin install seeulair-visitor@seeulair
  ```

> 來源請用 HTTPS 網址或 `seeulair/space-visitor-mcp`。`git@github.com:` 開頭的 SSH 網址要你的電腦有 GitHub 金鑰才抓得到。

> 外掛帶的連線是給 **Codex 對話**用的。ChatGPT 的一般聊天在雲端執行，碰不到這條連線：用 @ 選了外掛也不會有工具可呼叫，要照上面〈ChatGPT Desktop〉另外加成自訂連接器。

### ChatGPT Desktop

新增 MCP server 的入口與操作流程看官方說明 → <https://learn.chatgpt.com/docs/extend/mcp>

在「連接到自訂 MCP」畫面把類型切成**可串流 HTTP**，名稱填 `seeulair`，URL 填連接網址。標頭與「持有者權杖環境變數」**都留空**，存檔後重啟。

### 其他工具能不能用？看一個條件

不必查清單，你的工具只要能以 **streamable HTTP** 連線到遠端 MCP server，原則上就能連。這個服務不需要任何 header，所以只要填得進網址就行。

> ⚠️ 各家 client 的 MCP 支援每個月都在變，**我們不維護「支援／不支援」清單** —— 那種清單一定會過期，而過期的清單就是誤導。**你手上那個版本的實際介面才算數。**

## 2. 能做什麼

接上後你會看到八個**唯讀**工具：

| 工具 | 用途 |
| --- | --- |
| `get_exhibition` | 場域概況：名稱、介紹、網址、地點數、有沒有 AI 導覽，以及 VR 語音導覽播放頁 |
| `list_exhibits` | 地點、場內設施列表，可用關鍵字篩選 |
| `get_exhibit` | 單一地點的介紹、照片、連結、文件、影片，附直接開啟該地點的網址，以及它在平面圖上的位置與鄰近地點 |
| `get_route` | 平面圖上走到某個地點的路線，跟場域機台同一套算法，可經樓梯、電梯、手扶梯跨樓層；每層一段，附沿途經過的地點與畫出路線的網頁 |
| `list_panoramas` | 360° 環景圖列表，依區域或樓層分組，附直接開啟的網址與檢視方法 |
| `get_vr_guide` | VR 語音導覽：每段走過的環景、介紹的地點、旁白，附可以直接聽的播放頁 |
| `list_exhibition_events` | 活動行程（講座、導覽、工作坊），時間以場館時區顯示 |
| `list_faq_questions` | 主辦單位整理的常見問題（只有題目） |
| `ask_ai_guide` | 問場域自己的 AI 導覽，答案來自主辦單位的知識庫 |

第一次用，貼這句就好，AI 會先問你想看什麼：

> 用 Seeulair 帶我逛「小步旅行 × 野柳地質公園 YEHLIU GEOPARK」：https://space.seeulair.com/rrqexykw。先問我想看什麼。

在現場掃到 Seeulair 的 QR code，會打開這個場域的入口頁（`https://visit.seeulair.com/go/場域代碼`），上面有一鍵開啟 AI 助理並帶入這句提問的按鈕。

也可以直接問：

- 「https://space.seeulair.com/rrqexykw 有哪些景點？」
- 「女王頭在哪？給我連結。」
- 「我在現場，遊客中心在哪？」
- 「這個場域有哪些環景圖？怎麼看？」

更多範例 → [範例 Prompt](docs/prompts.md)　｜　工具欄位詳表 → [MCP 工具詳表](docs/tools.md)

### 環景圖怎麼看

AI 會給你直接開啟某張環景圖的網址，用手機或電腦的瀏覽器打開：

| 想做的事 | 電腦 | 手機、平板 |
| --- | --- | --- |
| 觀看四周 | 按住滑鼠左鍵拖曳 | 單指滑動 |
| 拉近、拉遠 | 滾動滑鼠滾輪 | 雙指縮放 |
| 移動到下一張環景圖 | 點擊畫面中的標誌，或從右側的環景圖清單直接挑一張 | 同左 |
| 切換區域或樓層 | 畫面上方的下拉選單 | 同左 |
| 查看地點資訊 | 點擊地點上的節點 | 同左 |

## 3. 資料處理與權限

1. MCP 提供的是場域資料查詢工具，沒有報名、購票、聯絡主辦單位與店家或修改場域資料的工具。
2. 查詢場域與 AI 導覽的問題會送到 Seeulair 訪客服務。`ask_ai_guide` 會由服務端使用 AWS Bedrock 產生回答；問題文字因此會交由服務及其 Bedrock 處理流程處理。
3. 查詢結果會回到你使用的 AI 工具，並由該工具依其資料處理方式提供模型回覆。
4. 記錄、保留期限、Bedrock 資料處理條件及其他資料控制，請以[隱私政策](https://support.seeulair.com/article?subject=6)及服務端現行設定為準。本文件不對尚未獨立驗證的保存、訓練或刪除行為作保證。

## 4. 連不上？

最常見的三個原因：

1. **`/mcp` 看不到工具** —— 多半是 Claude Code 的資料夾 scope 問題，見 [設定你的 AI 工具](#1-設定你的-ai-工具) 的 scope 警告。
2. **查不到某個場域** —— 網址打錯、場域還沒上架，或主辦設了驗票／限現場參觀。
3. **AI 導覽回「稍後再試」** —— AI 導覽額度是整個服務每分鐘最多 8 次、同一位使用者最多 4 次，等一分鐘再問；其他工具不受影響。

完整除錯與一行自檢指令 → [疑難排解](docs/troubleshooting.md)

## 5. 用 Skill 協助查詢

完成 MCP 連線後，如果你的 AI 工具能載入 Agent Skills，可使用[逛場域 Skill](skills/README.md)。Skill 會引導 AI 從網址取出場域代碼、先核對開放期間，再查地點、活動或問 AI 導覽，並分清楚哪些是主辦單位資料、哪些是推測。

## 6. 問題回報

- 安裝或使用問題 → [開一張 issue](https://github.com/seeulair/space-visitor-mcp/issues/new/choose)
- 場域內容有誤（地點、活動、介紹）→ 請聯絡該場域的主辦單位，我們不經手主辦單位資料
- 安全性問題 → 見 [SECURITY.md](SECURITY.md)，**請勿**開公開 issue
- 其他 Seeulair 產品問題 → [支援中心](https://support.seeulair.com)

本 repo 是官方安裝說明文件，**目前不開放外部 PR** —— 發現錯誤或有建議，請改開 issue，不用先 fork。

## 7. 授權

本 repo 的文件、Agent Skill、`server.json` 與設定範例以 [MIT](LICENSE) 授權 —— 歡迎轉載、翻譯、引用，請保留著作權標示。

本 repo **不含服務端原始碼**。
