# 工具詳表

九個工具都是**唯讀**的。每個工具都帶 `short_id`，也就是場域網址的最後一段：`https://space.seeulair.com/rrqexykw` 的 `short_id` 是 `rrqexykw`。

每個工具都有顯示名稱（MCP annotation 的 `title`）：`get_exhibition` Get venue、`list_exhibits` List places、`get_exhibit` Get place、`get_route` Get walking route、`list_panoramas` List panoramas、`get_vr_guide` Get VR guide、`list_faq_questions` List FAQ questions、`list_exhibition_events` List venue events、`ask_ai_guide` Ask the AI guide。`ask_ai_guide` 每次回答可能不同，所以不標 `idempotentHint`，其他八個都標。

`locale` 在每個工具都是選填，預設 `zh-cht`（繁體中文）。可傳 `en`、`ja`、`ko` 等；該語系沒有內容時，退回繁體中文，再退回英文。

## `get_exhibition(short_id, locale?)`

場域概況。

| 欄位 | 說明 |
| --- | --- |
| `title` | 場域名稱 |
| `introduction` | 主辦單位寫的介紹 |
| `url` | 場域網址 |
| `cover_url` | 封面圖 |
| `product_count` | 地點與設施數 |
| `faq_count` | 常見問題數 |
| `ai_guide_available` | 有沒有開 AI 導覽 |
| `tour_url` | VR 語音導覽播放頁；沒有導覽（或主辦單位隱藏導覽）時為 `null` |

**開放期間與地點不是獨立欄位。** 主辦單位有寫的話會在 `introduction` 裡。

## `list_exhibits(short_id, query?, locale?)`

| 參數 | 必填 | 說明 |
| --- | --- | --- |
| `query` | ❌ | 以空白分開的關鍵字，例如「伴手禮 第三航廈」。每個詞都要出現在名稱、副標題、`where` 或介紹裡才算符合，不分大小寫、跨語系比對。留空列出全部 |

回傳 `{total, exhibits}`：`total` 是符合的總數，`exhibits` 每筆有 `node_id`、`name`、`subtitle`、`where`。超過 50 筆時只回前 50 筆，並附 `narrow_by`：最常見的樓層或區域詞和筆數，例如 `{"word": "3F", "count": 289}`，用它再搜一次。`subtitle` 常是地點編號，例如「H 區｜攤位 H08」；`where` 是所在的區域與環景，例如「Terminal 3 第三航廈 · D12~D13：手信坊」，不在任何環景裡時改用平面圖的樓層名（例如「5F」），所以同名設施（各層的電梯、緊急出口）分得出樓層；兩者都沒有時為 `null`。地點和場內設施（服務台、入口）都在這份清單裡。

結果在 20 筆以內時，每筆再附 `summary`（介紹的前 100 字）與 `view_url`（輕量頁面）。這樣通常不必逐筆呼叫 `get_exhibit` 就能推薦並附上連結，回覆會快一輪。

關鍵字命中少於 5 筆時，還會補上語意相近的地點，例如搜「特產」可能找到伴手禮店。這些結果標 `related: true`，只是相近、不一定符合，要看 `summary` 自己判斷。所以用使用者的原話搜一次通常就夠了，不必換同義詞重搜。

## `get_exhibit(short_id, node_id, locale?)`

單一地點的 `description`、`photos`、`links`、`documents`、`videos`，以及 `url`：直接在虛擬場域開啟這個地點的網址。`node_id` 來自 `list_exhibits`。

`panorama` 是這個地點所在的環景圖（`name`、`url`）；地點沒有綁定環景圖，或那張環景圖所在的區域已停用時為 `null`。

`view_url` 是這個地點的輕量頁面：可以環視的實景環景、平面圖上標出的位置、介紹，聊天 App 會顯示環景封面的預覽卡。**要給使用者「看實境」「看位置」的連結時，給 `view_url`。**

`floor_plan` 是這個地點在平面圖上的位置，不在任何平面圖上時為 `null`：

| 欄位 | 說明 |
| --- | --- |
| `area` | 區域或樓層名稱 |
| `map_image_url` | 平面圖底圖 |
| `map_aspect_ratio` | 底圖寬高比 |
| `x_percent` / `y_percent` | 位置，以底圖左上角為原點的百分比 |
| `booth_code` | 地點編號；只有地點式平面圖才有 |
| `nearby` | 最近的 4 個地點（`name`；地點式平面圖另有 `booth_code` 與 `node_id`，可直接交給 `get_exhibit`；環景圖釘式另有 `panorama_short_id`，以及那個環景主要地點的 `node_id`，沒有地點時為 `null`），由近到遠 |

`around_here` 是從這個地點所在的環景，下一步可以去哪裡；地點不在環景裡時為 `null`：

| 欄位 | 說明 |
| --- | --- |
| `same_panorama` | 同一個環景裡看得到的其他地點（`node_id`、`name`、`view_url`），最多 6 個 |
| `walk_to` | 從這裡走得到的隔壁環景（`name`、`view_url`），最多 6 個 |

**帶使用者逛的時候，用它和 `nearby` 提下一站。**

平面圖支援指路時，`floor_plan` 另有 `route_url`（見 `get_route`）。

**問「在哪裡」時給這張底圖或標出位置，不要自己畫地圖；問「怎麼走」時用 `get_route`，不要自己推算步行路線、距離或時間。** 平面圖的方向不一定是上北下南，描述方位時以「圖上的左右上下」為準。

## `get_route(short_id, to_node_id, from_node_id?, locale?)`

平面圖上走到某個地點的路線，算法跟場域機台相同：沿走道走、避開牆和攤位，需要時經場域設定的樓梯、電梯、手扶梯換樓層。給了 `from_node_id`（訪客所在的地點）就從那裡出發，否則從預設起點出發：場域設了樓層之間的連結時，用樓層順序中第一個設了預設起點的平面圖（通常是入口）；沒有連結時，各層各自獨立，用目的地那一層自己的預設起點。

| 欄位 | 說明 |
| --- | --- |
| `from` | 起點地點（`name`、`booth_code`、`node_id`）；從預設起點出發時為 `null` |
| `to` | 目的地（`name`、`booth_code`、`node_id`） |
| `legs` | 每層一段，依走的順序 |
| `legs[].area` | 這一段所在的樓層或區域 |
| `legs[].via` | 這一段沿路依序經過的地點，最多 6 個，可當地標描述路線 |
| `legs[].take` | 這一段走完要搭的樓梯、電梯或手扶梯（`name`、`kind`、`to_area`）；最後一段為 `null` |
| `distance_m` | 平面圖有比例尺時的步行距離（公尺），沒有時為 `null` |
| `route_url` | 在平面圖上畫出每一段路線的網頁 |

地點不在新式平面圖上、起點和地點在不同樓層但場域沒有設定樓層之間的連結、找不到可用的預設起點又沒給出發地點時，會回傳說明原因的錯誤。**`distance_m` 是 `null` 時不要猜距離或時間。**

## `list_panoramas(short_id, locale?)`

360° 環景圖，依區域或樓層分組，順序和場域網頁相同（停用的區域不列，沒有區域的環景圖併入第一區）。

| 欄位 | 說明 |
| --- | --- |
| `how_to_view` | 給訪客的檢視方法：拖曳觀看四周、滾輪或雙指縮放、點標誌或右側清單換張、上方選單換區域、點節點看地點 |
| `areas[].area` | 區域或樓層名稱 |
| `areas[].panoramas[].name` | 環景圖名稱 |
| `areas[].panoramas[].url` | 在完整場域裡直接開啟這張環景圖的網址（`?scene=`） |
| `areas[].panoramas[].view_url` | 只有這張環景圖的輕量頁面，附平面圖位置與預覽卡；給人看時用這個 |
| `areas[].panoramas[].cover_url` | 縮圖 |
| `areas[].panoramas[].is_default` | 是否為打開場域時的第一張 |
| `areas[].panoramas[].exhibit_count` | 綁在這張環景圖的地點數 |

環景圖名稱由主辦單位填寫，有些是檔名（例如 `梅庭二.jpg`），照原樣呈現。

## `get_vr_guide(short_id, locale?)`

VR 語音導覽：主辦單位錄好的語音帶著訪客走過一連串環景，分成好幾段。只回傳訪客語言的腳本，沒有就退回英文；主辦單位隱藏導覽時 `tours` 為空。

| 欄位 | 說明 |
| --- | --- |
| `tours[].name` | 導覽名稱，可能是空的 |
| `tours[].tour_url` | 播放頁：按「開始導覽」後有語音、字幕，鏡頭照腳本轉動、換環景，介紹到地點時跳出地點卡，每段播完自動接下一段 |
| `tours[].sections[].section` | 第幾段 |
| `tours[].sections[].duration_seconds` | 長度（秒） |
| `tours[].sections[].panoramas` | 這段走過的環景 |
| `tours[].sections[].exhibits` | 這段介紹的地點（`node_id`、`name`），可再用 `get_exhibit` 查 |
| `tours[].sections[].narration` | 旁白文字 |
| `tours[].sections[].has_audio` | 有沒有語音 |
| `tours[].sections[].url` | 從這一段開始播的網址 |

地點的 `get_exhibit` 回傳的 `view_url` 頁面上，也會列出「VR 語音導覽有介紹這個地點：從第 N 段開始聽」，以及主辦單位為地點錄的「語音介紹」。

## `list_exhibition_events(short_id, include_past?)`

| 參數 | 必填 | 說明 |
| --- | --- | --- |
| `include_past` | ❌ | 也回傳已結束的活動。預設 `false` |

依開始時間排序。全天活動給 `start_date` / `end_date`，有時段的給 `start_local` / `end_local`，都是**場館時區**，另附 `timezone` 與 `location`。

## `list_faq_questions(short_id, locale?)`

主辦單位整理的常見問題，**只有題目**。要答案時，把題目交給 `ask_ai_guide`。

## `ask_ai_guide(short_id, question, history?, locale?)`

| 參數 | 必填 | 說明 |
| --- | --- | --- |
| `question` | ✅ | 訪客的問題，用訪客自己的語言，最多 4,000 字 |
| `history` | ❌ | 同一段對話先前的問答，每則 `{"role": "user" \| "assistant", "text": "..."}`，只保留最後 19 則 |
| `locale` | ❌ | `cited_exhibits` 連結的語系；答案本身跟著提問語言 |

回傳 `answer`、`cited_exhibits`（答案提到的地點，各帶 `node_id` 與直連 `url`）與 `followup_questions`。

### 用量上限（最常踩的坑）

AI 導覽額度是**整個服務每分鐘最多 8 次，同一位使用者最多 4 次**。超過時回「稍後再試」。**不要重複問同一題**；地點資料答得出來的問題，先用其他工具查。

## Prompt：`guided_visit(short_id, interests?, time?)`

開始一段導覽：AI 會先介紹場域、問你的興趣或時間，然後一站一站帶你逛，每站都附上可以看環景與平面圖的連結。支援 MCP prompt 的 AI 工具會把它顯示成可以直接點的起手式。

| 參數 | 必填 | 說明 |
| --- | --- | --- |
| `short_id` | ✅ | 場域代碼 |
| `interests` | ❌ | 你感興趣的主題 |
| `time` | ❌ | 你有多少時間 |

不用這個 prompt 也可以，直接說「帶我逛 https://space.seeulair.com/…」即可。
