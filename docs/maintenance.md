# 維運說明（給本 repo 維護者）

## 與服務端的對應

服務端是內部 GitLab 的 `lair-space-visitor-mcp`，決策紀錄在它的 `docs/decisions.md`。服務端另有英文說明頁 `https://visit.seeulair.com/docs` 與繁中說明頁 `https://visit.seeulair.com/docs/zh`，給上架審核與直接連過去的人看。

服務端改了工具名、參數或回傳欄位，同一個發布週期內更新本 repo 的 `README.md`、`docs/tools.md`、`skills/`，以及服務端的兩個說明頁。

## 實測紀錄

README 只能寫實測過的設定方式。下表記錄誰在什麼時候、用哪個版本實測過。

| 工具 | 日期 | 結果 |
| --- | --- | --- |
| Claude Code 2.1.341 | 2026-12-11 | 可用：照 README 指令設定後 `claude mcp list` 顯示 Connected；當時六個工具都列得出來，查展覽、列攤位、問 AI 導覽、列活動皆正常 |
| Claude（網頁版、桌面版）自訂連接器 | 未實測 | |
| Codex CLI 0.175.0 | 2026-12-11 | 可用：`codex mcp add` 判定為不需認證（Auth 欄顯示 Unsupported）。修正前會跳出 account.seeulair.com 登入，見〈不要讓 endpoint 廣告 OAuth〉。尚未在 Codex 對話裡實際呼叫工具 |
| ChatGPT Desktop | 未實測 | |

**發布前把「未實測」的列補齊。** 測不過的工具，從 README 拿掉該段，不要改寫成「不支援」。

## 支援清單同步規則

### ⚠️ 不要寫「不支援清單」

各家 client 的 MCP 支援每個月都在變，**任何寫死的清單都會過期，而過期的清單就是誤導**。負面斷言的危害最大，因為它會叫使用者不要嘗試。

→ 改為**給判斷條件**：能以 streamable HTTP 連遠端 MCP server，就能連。清單只保留實測過的，並註明以讀者手上版本為準。

### ⚠️ 非必要不列舉 AI 工具名

判斷標準：**把工具名拿掉之後，讀者還知道這句適用於他嗎？**

- **還知道 → 拿掉。**
- **不知道了 → 留著。** 例：「多半是 Claude Code 的資料夾 scope 問題」。

具名只該出現在**安裝指令**，以及**某工具特有的行為或坑**。其餘一律寫「你的 AI 工具」。封閉列舉改成舉例：寫「例如 Anthropic、OpenAI、Google」。

## 稱謂規則

對使用者說話一律用「**Seeulair**」或「**我們**」／「**本服務**」，不要用法人名或 KingOne Design。例外只有 `LICENSE` 的 Copyright 行，寫登記名稱 King One Interactive Technology Co., Ltd.。

## 內容 SoT 規則

- 本 repo 的 `README.md` 是安裝說明的**唯一 SoT**。
- 行銷文章、社群公告**不得抄錄安裝指令原文**，一律連回本 repo。

## endpoint 變更

`.github/workflows/endpoint-liveness.yml` 每日檢查 `initialize` 回 200、`tools/list` 列出八個工具，以及 `/mcp` 的 OAuth metadata 宣告沒有授權伺服器。排程是 UTC 01:00（台北 09:00），也可以在 Actions 分頁手動觸發。GitHub 會在 repo 60 天沒有活動時自動停用排程 workflow，收到通知時到 Actions 分頁重新啟用。CI 轉紅時，先確認 URL 與工具清單，再同步更新 `README.md`、`docs/troubleshooting.md`、`docs/tools.md`、`server.json`、`.mcp.json`。

### ⚠️ 不要讓 endpoint 廣告 OAuth

2026-12-16 起連接網址是 `https://visit.seeulair.com/mcp`，訪客版有自己的網域（服務端決策 D59）。2026-12-16 實測：

| 路徑 | 狀態 |
| --- | --- |
| `/.well-known/oauth-protected-resource` | 404 |
| `/.well-known/oauth-protected-resource/mcp` | 200，`authorization_servers` 為空 |
| `/.well-known/oauth-authorization-server` | 404 |
| `POST /mcp` 不帶認證 | 200，不帶 `WWW-Authenticate` |

**免登入體驗靠兩件事：**

1. **`/mcp` 永遠不回 401**，也不帶 `WWW-Authenticate`。不要在 `/mcp` 前面加任何認證層。
2. **`/.well-known/oauth-protected-resource/mcp` 一定要回 200，而且 `authorization_servers` 為空。** 有些 client（例如 Codex）不等 401，加入時就主動探測 OAuth。2026-12-11 舊網域實測過：這個路徑 404 時，Codex 退回網域根目錄那份展商版設定，跳出訪客用不到的 account.seeulair.com 登入（服務端決策 D21）。

舊網址 `https://lair-space-mcp.seeulair.com/visitor` 是展商版的網域，為了已經加過連接器的人仍然轉給訪客版：`POST /visitor` 由 nginx 轉到 `/mcp`（不轉址，client 多半不跟 POST 轉址），`/.well-known/oauth-protected-resource/visitor` 由 nginx 回固定的 `authorization_servers: []`，`/visitor/*` 的網頁 301 到新網域。這三條在服務端 README 的〈部署〉。

改 nginx 或搬網域時，兩件事都要重新驗證。

## 外掛市集

repo 根目錄就是一個外掛，同時是只列這一個外掛的市集：

| 檔案 | 給誰讀 |
| --- | --- |
| `.agents/plugins/marketplace.json` | Codex（App 的「新增外掛市集」、`codex plugin marketplace add`） |
| `.codex-plugin/plugin.json` | Codex 外掛本體：名稱、說明、圖示、範例 prompt、`skills`、`mcpServers` |
| `.claude-plugin/marketplace.json`、`.claude-plugin/plugin.json` | Claude Code（`/plugin marketplace add`） |
| `.mcp.json` | 兩邊共用的連線設定，只有 `/mcp` 一個網址，**不要加 `oauth_resource` 或任何 header** |
| `assets/logo.png` | 外掛圖示，和服務端的 `icon.png` 同一張 |

- endpoint 變更時 `.mcp.json` 也要改（見上一節）。
- 工具或 Skill 有實質變更時，兩份 `plugin.json` 的 `version` 一起往上加，已安裝的人才會收到更新。
- 改完用兩個指令自檢：`claude plugin validate .`（`CLAUDE.md` 不會被載入的警告可以忽略，它是給維護者看的），以及在暫時的 `CODEX_HOME` 裡 `codex plugin marketplace add <本機路徑>` 加 `codex plugin add seeulair-visitor@seeulair`，確認 `codex mcp list` 的 Auth 是 `Unsupported`。

## 關於 `server.json`

`server.json` 是官方 MCP Registry 的發布用 metadata，**尚未發布**。發布前：

1. 確認 namespace `com.seeulair/visitor`：用 `seeulair.com` 的 DNS TXT 驗證。加 TXT 時保留同一筆 record set 的其他值。
2. 用 `mcp-publisher validate server.json` 檢查。
3. 發布後確認官方 API 顯示預期版本、`active` 及 `isLatest`。

[官方網域驗證說明](https://github.com/modelcontextprotocol/registry/blob/main/docs/modelcontextprotocol-io/authentication.mdx)

### 下游目錄

- **ChatGPT 外掛**：送審套件在服務端 repo 的 `chatgpt-plugin/`（服務端決策 D19）。
- **OpenAI Plugins Directory（準備送審）**

  OpenAI 套件與審查材料位於 [`distribution/openai/`](../distribution/openai/)。ZIP 可用以下指令產生：

  ```bash
  distribution/openai/build.sh
  ```

  產物為 `artifacts/seeulair-visitor-openai.zip`。上架前請依 [審查測試與 Demo 腳本](openai-review.md) 執行測試，再由已完成 OpenAI 身分驗證的組織管理者上傳 ZIP 至 OpenAI Plugins 提交入口、完成 MCP 網域驗證及審查流程。此套件目前是送審準備，**不代表已提交、核准或正式上架**。
- **Meta Muse 國際目錄**：服務端名稱、工具說明已改英文，說明頁的營運者改用登記名稱（服務端決策 D11、D12）。上架進度待補。
- **Glama** 會同步官方 Registry 的遠端條目；本服務免登入，不需要提供測試金鑰。
- **Anthropic Connectors Directory** 有自己的公開目錄審核。[Anthropic 公開目錄政策](https://support.claude.com/en/articles/13145358-anthropic-software-directory-policy)

## 連結規範

`.github/` 底下的連結**一律用絕對 URL**。issue 與 PR 模板會被渲染在 repo 之外的頁面，相對路徑在那裡會解析錯。

repo 內的 `README.md`、`docs/`、`skills/` 之間用相對路徑即可。

## 刻意不做的事

參考 [invoice-mcp](https://github.com/mdata-group/invoice-mcp) 對 34 個專案的統計，以下普及率都低於 50%，刻意不做。**看到這節請不要「順手補齊」。**

| 項目 | 不做的理由 |
| --- | --- |
| `CODE_OF_CONDUCT.md` | 維護者只有內部團隊，且不收外部 PR |
| `CHANGELOG.md` | 改用 GitHub Release notes |
| `examples/` 目錄 | 範例已全在[範例 Prompt](prompts.md) |
| FAQ 章節 | 內容已落在[疑難排解](troubleshooting.md) |
| `docs/` index | 只有 4 個檔，README 已直連全部 |
| `CONTRIBUTING.md` | 不收外部 PR，放這份檔案等於暗示歡迎貢獻；政策一行寫在 README〈問題回報〉與 PR 模板，兩處措辭要一致 |

demo GIF 和截圖**可以做**：這個服務免登入，錄得到不含個人資料的公開試玩。要做時先定截圖規格再放。

README 的截圖在 `assets/screenshots/`，規格：野柳地質公園（`rrqexykw`）的女王頭地點頁、平面圖位置與 VR 語音導覽，繁中介面，視窗 390×664、JPEG 品質 85，從正式站 `https://visit.seeulair.com` 截取。頁面配色或版面改了就照同一規格重截。
