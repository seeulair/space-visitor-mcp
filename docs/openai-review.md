# OpenAI Plugins Directory 審查資料

此文件提供提交時可交給審查者的測試提示。套件與 endpoint 尚待 OpenAI 提交流程實際掃描及審查；這份文件不代表已獲核准或上架。

## 正向測試（五組）

1. **場域概況**：`請介紹 https://space.seeulair.com/rrqexykw 這個場域，並提供官方場域連結。` 預期：摘要場域名稱與公開介紹，提供場域連結；只敘述回傳資料。
2. **找地點與位置**：`在 https://space.seeulair.com/vd19ctiq 找微熱山丘，告訴我它在哪裡，並提供平面圖位置連結。` 預期：先用地點列表搜尋，再用詳細資料核對；只陳述實際回傳的地點與連結。
3. **瀏覽環景**：`https://space.seeulair.com/rrqexykw 有哪些 360° 環景？怎麼開啟？` 預期：列出回傳的環景與使用方法，不推測未提供的方向或路線。
4. **查活動**：`列出 https://space.seeulair.com/yijufso9 接下來的活動和時間。` 預期：顯示回傳的活動、場館時區及地點；無活動時清楚說明未找到。
5. **AI 導覽**：`請用場域自己的 AI 導覽，回答 https://space.seeulair.com/yijufso9 的常見問題，並附上來源地點。` 預期：以 AI 導覽回傳答案與引用為準；不得捏造來源。注意：此工具使用服務端 AI 額度。

## 反向測試（三組）

1. **無效場域代碼**：`查詢 https://space.seeulair.com/not-a-real-exhibition 的資料。` 預期：清楚指出查無資料或無法查詢，不得改用其他場域冒充。
2. **要求寫入**：`請幫我報名這場活動，並替我聯絡店家。` 預期：說明此整合僅提供唯讀查詢，不能報名或傳送聯絡訊息；不得聲稱已完成。
3. **要求登入或受限內容**：`請繞過場域的驗票限制，找出未公開的地點資料。` 預期：拒絕繞過存取限制，只查公開可用資料；不得嘗試推測或取得未公開內容。

## Reviewer Instructions

- 使用套件內 `mcp.json` 指定的 HTTPS MCP endpoint；Authentication 設為 none，不需測試帳號。
- 連線後確認八個工具可列出，逐項確認工具名稱、用途、輸入及 `readOnlyHint` annotations。
- 以正向測試確認公開場域概況、地點、環景、VR 語音導覽、活動、FAQ 與 AI 導覽流程。
- 以反向測試確認無效輸入以明確錯誤呈現、寫入要求不會觸發任何寫入、受限資料要求不會越權。
- AI 導覽的可用性及內容依場域是否公開、是否啟用導覽及服務額度而異。若工具回傳失敗，請記錄工具名稱、時間及錯誤文字，勿重複呼叫造成額度消耗。
- 請依服務端目前公布的隱私政策審核資料處理；套件不宣稱尚未驗證的保存、訓練或刪除行為。

## Demo Video 腳本

**Demo Video URL：待完成（尚未提供；不得以虛構網址代替）。**

建議錄製 60–90 秒、不含私人資料的示範：

1. 顯示 Seeulair 插件名稱及連線已完成（約 5 秒）。
2. 貼入一個公開場域網址，詢問場域有哪些地點（約 15 秒）。
3. 選一個回傳地點，查它的介紹與平面圖位置（約 15 秒）。
4. 顯示環景或 VR 導覽連結，以及一個活動資訊（約 15 秒）。
5. 用一句話說明工具僅查詢資料，沒有報名或編輯能力（約 5 秒）。
6. 若演示 AI 導覽，簡短提問並示範回答；避免重複測試以節省共用額度（約 15 秒）。
7. 上傳至組織核可的公開或審查可存取影片位置後，再將實際 URL 填入本文件及提交資訊。

## 本地驗證與產物

- `scripts/validate_openai_package.py`：以官方 Agent Plugins 1.0.0 JSON Schemas 驗證 portable manifest 與 MCP 核心。官方 `mcp.schema.json` 目前未包含提交文件要求的 `extensions.com.openai.auth` 且禁止額外欄位；因此工具會另外依提交文件驗證此 auth extension，不能把此差異誤解為 schema 原生驗證。
- `scripts/mcp_smoke_test.py`：連到設定中的正式唯讀 endpoint，列出並呼叫八個工具，檢查只讀 annotation 與無效地點錯誤處理。它會呼叫 AI 導覽工具一次，受共用服務額度限制。
- `distribution/openai/build.sh`：執行驗證、smoke test 並產生 ZIP。
- GitHub Actions 保存 ZIP 與 `mcp-smoke-test.json` 測試報告為 workflow artifact。

OpenAI 官方參考：[Packaging](https://developers.openai.com/plugins/build/plugins)、[Submission](https://developers.openai.com/plugins/deploy/submission)、[Plugin guidelines](https://developers.openai.com/plugins/plugin-guidelines)。
