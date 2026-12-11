# CLAUDE.md

這個 repo 是 **Seeulair 訪客 MCP 的公開安裝說明文件**。不含服務端原始碼，讀者是**一般參觀者**，不是工程師。服務端在內部 GitLab 的 `lair-space-visitor-mcp`；本 repo 在內部 GitLab 另有一份 `lair-space-visitor-mcp-install`，以 GitHub 這份為準。

## 動筆前先讀這個

**[`docs/maintenance.md`](docs/maintenance.md) 是本 repo 所有寫作規則的 SoT。改任何文件前先讀它。**

## 最常被違反的四條

1. **不要列「支援／不支援哪些 AI 工具」的清單。** 給判斷條件：能用 streamable HTTP 連遠端 MCP server 就能連。→ 〈不要寫「不支援清單」〉
2. **非安裝段落不要列舉工具名。** 拿掉工具名後讀者還知道這句適用於他，就是多餘。→ 〈非必要不列舉 AI 工具名〉
3. **`.github/` 底下的連結一律用絕對 URL。** → 〈連結規範〉
4. **不要替 `/visitor` 加上 OAuth 或 401。** 免登入體驗靠的是它永遠不回 401。→ 〈不要讓 endpoint 廣告 OAuth〉

## 硬規則

- **本 repo 不收外部 PR。** 不要新增任何暗示歡迎外部貢獻的內容。
- **`README.md` 是安裝說明的唯一 SoT。** 不要在其他地方複製安裝指令原文。
- 對使用者說話用「**Seeulair**」或「我們」／「本服務」，**不要用法人名**。例外只有 `LICENSE` 的 Copyright 行。
- 工具名、參數、回傳欄位以服務端程式為準；服務端改了，同一個 commit 週期內更新 `README.md`、`docs/tools.md`、`skills/`。

## 語言

繁體中文（台灣用語）。程式碼識別字、指令、專有名詞維持原文。
