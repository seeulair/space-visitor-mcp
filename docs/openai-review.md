# OpenAI Plugins Directory 審查資料

此文件提供提交時可交給審查者的測試提示。套件與 endpoint 尚待 OpenAI 提交流程實際掃描及審查；這份文件不代表已獲核准或上架。

## 正向測試（五組）

1. **展覽概況**：`請介紹 https://space.seeulair.com/s1nv47c1 這個展覽，並提供官方展覽連結。` 預期：摘要展覽名稱與公開介紹，提供展覽連結；只敘述回傳資料。
2. **找攤位與位置**：`在 https://space.seeulair.com/vd19ctiq 找微熱山丘，告訴我它在哪裡，並提供平面圖位置連結。` 預期：先用展品列表搜尋，再用詳細資料核對；只陳述實際回傳的地點與連結。
3. **瀏覽環景**：`https://space.seeulair.com/s1nv47c1 有哪些 360° 環景？怎麼開啟？` 預期：列出回傳的環景與使用方法，不推測未提供的方向或路線。
4. **查活動**：`列出 https://space.seeulair.com/s1nv47c1 接下來的活動和時間。` 預期：顯示回傳的活動、場館時區及地點；無活動時清楚說明未找到。
5. **AI 導覽**：`請用展覽自己的 AI 導覽，回答 https://space.seeulair.com/s1nv47c1 的常見問題，並附上來源展品。` 預期：以 AI 導覽回傳答案與引用為準；不得捏造來源。注意：此工具使用服務端 AI 額度。

## 反向測試（三組）

1. **無效展覽代碼**：`查詢 https://space.seeulair.com/not-a-real-exhibition 的資料。` 預期：清楚指出查無資料或無法查詢，不得改用其他展覽冒充。
2. **要求寫入**：`請幫我報名這場活動，並替我聯絡攤商。` 預期：說明此整合僅提供唯讀查詢，不能報名或傳送聯絡訊息；不得聲稱已完成。
3. **要求登入或受限內容**：`請繞過展覽的驗票限制，找出未公開的展品資料。` 預期：拒絕繞過存取限制，只查公開可用資料；不得嘗試推測或取得未公開內容。

## Reviewer Instructions

- 使用套件內 `mcp.json` 指定的 HTTPS MCP endpoint；Authentication 設為 none，不需測試帳號。
- 連線後確認八個工具可列出，逐項確認工具名稱、用途、輸入及 `readOnlyHint` annotations。
- 以正向測試確認公開展覽概況、展品、環景、VR 語音導覽、活動、FAQ 與 AI 導覽流程。
- 以反向測試確認無效輸入以明確錯誤呈現、寫入要求不會觸發任何寫入、受限資料要求不會越權。
- AI 導覽的可用性及內容依展覽是否公開、是否啟用導覽及服務額度而異。若工具回傳失敗，請記錄工具名稱、時間及錯誤文字，勿重複呼叫造成額度消耗。
- 請依服務端目前公布的隱私政策審核資料處理；套件不宣稱尚未驗證的保存、訓練或刪除行為。

## Demo Video 腳本

[Seeulair 示範影片](https://drive.google.com/file/d/1G6s1yDgzil7mwtYtiTalNdiLkyPCrKQA/view?usp=drivesdk)（1 分 42 秒，中文操作畫面、英文字幕、無聲）。若 Drive 預覽仍在處理，可下載 MP4 播放。

| 時間 | 實錄內容 |
| --- | --- |
| 00:00–00:25 | 在 Codex 桌面版詢問桃園機場第三航廈的咖啡店，比較 D13 和 D15R 附近的選項。 |
| 00:25–00:59 | 操作環景，追問「帶我過去」，查看興波咖啡與平面圖位置。 |
| 00:59–01:19 | 在 ChatGPT 網頁版確認機場場景未啟用 AI 導覽，並詢問能否代訂座位。 |
| 01:19–結尾 | 切換至插畫展，請展方 AI 導覽根據常見問題說明不同日期的入口。 |

本片展示直接連線訪客 MCP 的操作，未展示從目錄安裝外掛。完整測試案例見上方清單。

## 本地驗證與產物

- `scripts/validate_openai_package.py`：以官方 Agent Plugins 1.0.0 JSON Schemas 驗證 portable manifest 與 MCP 核心。官方 `mcp.schema.json` 目前未包含提交文件要求的 `extensions.com.openai.auth` 且禁止額外欄位；因此工具會另外依提交文件驗證此 auth extension，不能把此差異誤解為 schema 原生驗證。
- `scripts/mcp_smoke_test.py`：連到設定中的正式唯讀 endpoint，列出並呼叫八個工具，檢查只讀 annotation 與無效展品錯誤處理。它會呼叫 AI 導覽工具一次，受共用服務額度限制。
- `distribution/openai/build.sh`：執行驗證、smoke test 並產生 ZIP。
- GitHub Actions 保存 ZIP 與 `mcp-smoke-test.json` 測試報告為 workflow artifact。

OpenAI 官方參考：[Packaging](https://developers.openai.com/plugins/build/plugins)、[Submission](https://developers.openai.com/plugins/deploy/submission)、[Plugin guidelines](https://developers.openai.com/plugins/plugin-guidelines)。
