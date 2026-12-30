---
name: seeulair-visitor
description: 用已連線的 Seeulair 訪客 MCP 查 Seeulair Space 上的場域：場域概況、地點位置、路線指引、活動行程，以及排逛場域路線。處理場域代碼、開放期間核對與地點篩選。
license: MIT
---

# 用 Seeulair 訪客 MCP 逛場域

1. 使用已設定的 Seeulair 訪客 MCP。找不到 `get_exhibition` 等七個唯讀工具時，引導使用者閱讀[官方安裝指南](https://github.com/seeulair/space-visitor-mcp#1-設定你的-ai-工具)。
2. 從使用者給的網址取出場域代碼 `short_id`，也就是網址最後一段。沒有網址或代碼時先問，不要猜。
3. 先呼叫 `get_exhibition`。從 `introduction` 讀出開放期間，和今天日期比對；**場域已經結束時，先告訴使用者**，再問要不要繼續。
4. 依問題選工具：
   - **地點與設施**：`list_exhibits`。找特定品牌或主題用 `query` 篩選，可以放多個詞（例如「伴手禮 第三航廈」）；列全部超過 50 筆時只會拿到前 50 筆，改用 `narrow_by` 裡的區域詞再搜。使用者傳照片時，用幾個詞描述照片內容（招牌、商品、岩石形狀）再搜，認不出來就照實說。結果 20 筆以內會附 `summary` 與 `view_url`，夠用就直接推薦；要完整介紹、照片或連結時再呼叫 `get_exhibit`。
   - **環景圖**：`list_panoramas`。依區域列出，附上每張的 `view_url`（輕量頁面，聊天 App 有預覽卡；想進完整場域再給 `url`），並把 `how_to_view` 的檢視方法轉述給使用者。查單一地點時，`get_exhibit` 的 `panorama` 就是它所在的那張。
   - **活動**：`list_exhibition_events`。預設只有還沒結束的；使用者問過去的活動才帶 `include_past: true`。時間照原樣以場館時區呈現。
   - **想被帶著逛、想聽導覽**：`get_vr_guide`。給使用者 `tour_url`（手機打開按「開始導覽」，有語音、字幕、鏡頭自動轉）；想從某一段聽就給那段的 `url`。旁白文字可以拿來摘要每段在介紹什麼。
   - **某個地點在哪裡**：`get_exhibit` 的 `floor_plan`。給使用者 `view_url`（頁面上有環景與平面圖上的位置標示）或 `map_image_url`，說明位置（地點編號、圖上的左右上下）與 `nearby` 的鄰近地點；能在圖上標點就標。**不要自己畫地圖，也不要推算資料沒有的步行時間或距離。**
   - **怎麼走過去**：`get_route`。知道使用者在哪個地點就傳 `from_node_id`，否則從平面圖的預設起點出發。`legs` 每層一段：用各段 `via` 的地點當地標，換樓層時說 `take` 要搭的樓梯、電梯或手扶梯和要到哪一層，每段一兩句，再給 `route_url`（平面圖上畫好路線的網頁）。`distance_m` 是 `null` 時不說距離和時間。
   - **工具都查不到的細節**：照實說查不到。`get_exhibition` 的 `ai_guide_available` 是 `true` 時，告訴使用者可以到場域網頁（`url`）問那裡的 AI 導覽。
5. **分清楚資料與推測。** 主辦單位資料沒寫的事（開放時間、品牌風格、熱門程度）要明說查不到。依名稱或照片推測時，在回覆裡標明是推測。
6. **使用者想被帶著逛時，當導覽員，不要當查詢框。** 使用者已經說了興趣、時間或位置，就不要再問；互不相依的工具同一輪一起呼叫（例如 `get_exhibition` 和以興趣搜尋的 `list_exhibits`）。推薦要去的地點時，同一輪順便查 `list_exhibition_events`：活動裡寫著閉館或整修的地點就不排，或註明閉到何時。 一次推薦一到三個地點，各用一句話說為什麼適合使用者，附 `view_url`。記住使用者現在在哪個地點或環景，每次回答都用一個具體的下一站收尾：`get_exhibit` 的 `around_here`（同一個環景的其他地點、走得到的隔壁環景）或 `floor_plan.nearby`，有 `tour_url` 時也可以提語音導覽。
7. 排逛場域路線時，先用 `list_exhibits` 的 `where` 看各區有哪些地點，站與站之間用 `get_route` 確認走法，再依位置排出不走回頭路的順序，並把使用者在意的地點標出來。
