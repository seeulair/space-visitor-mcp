# 疑難排解

## 先跑這行自檢

```bash
curl -s -o /dev/null -w "%{http_code}\n" -X POST \
  https://visit.seeulair.com/mcp \
  -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"curl","version":"1.0"}}}'
```

**預期輸出 `200`。** 這代表服務活著。這個服務不需要金鑰，所以不會出現 401。

- 收到 `200` → 服務正常，問題出在你的 client 設定，往下看。
- 收到 `406` → 指令少了 `Accept` 那一行，照上面完整複製再跑一次。
- 收到連線錯誤、逾時或 5xx → 網路問題或服務異常，請[開一張 issue](https://github.com/seeulair/space-visitor-mcp/issues/new/choose)。

## `/mcp` 看不到 seeulair（Claude Code）

最常見的原因：`claude mcp add` 預設是 **local scope**，設定綁在你**執行指令當下的資料夾**。

自查它掛在哪個資料夾：

```bash
python3 - <<'PY'
import json, os
d = json.load(open(os.path.expanduser("~/.claude.json")))
if "seeulair" in (d.get("mcpServers") or {}):
    print("user scope：所有資料夾都看得到")
for path, proj in (d.get("projects") or {}).items():
    if "seeulair" in ((proj or {}).get("mcpServers") or {}):
        print(path)
PY
```

輸出的路徑必須等於你開 Claude Code 的資料夾。不對的話，改用 `--scope user` 重新加一次。

## 工具出現了，但 client 要我登入或授權

這個服務不需要登入。看到 OAuth 或「需要認證」畫面時：

1. 確認網址是 `https://visit.seeulair.com/mcp`，結尾是 `/mcp`。以前加過舊網址 `https://lair-space-mcp.seeulair.com/visitor` 的也還能用，但那個網域的其他路徑是主辦單位管理用的服務，**需要**登入；建議刪掉重加新網址。
2. 確認設定裡沒有填 `Authorization` 或其他 header。
3. 還是跳登入 → 請[開一張 issue](https://github.com/seeulair/space-visitor-mcp/issues/new/choose)，附上工具名稱與版本。

## 查不到某個場域

1. **網址或代碼打錯** —— 代碼是場域網址最後一段，大小寫要一致。
2. **場域還沒上架**，或主辦已下架。
3. **主辦設了驗票或限現場參觀** —— 這類場域刻意不開放給 MCP 查詢，在場域網頁上看得到也一樣。

## AI 導覽回「稍後再試」

AI 導覽額度是整個服務每分鐘最多 8 次、同一位使用者最多 4 次，等一分鐘再問。其他工具不受影響。

另一種情況是該場域**沒有開 AI 導覽**，`get_exhibition` 的 `ai_guide_available` 會是 `false`，這時只能用其他工具查。

## 資料好像不是最新的

場域資料有最多約 **60 秒**的快取。主辦單位剛改的內容，等一分鐘再查。

## 答案和場域網頁不一樣

地點、活動、介紹的內容都由各場域的主辦單位提供。內容有誤請聯絡主辦單位；MCP 回傳的和網頁不一致，才是我們的問題，請[開一張 issue](https://github.com/seeulair/space-visitor-mcp/issues/new/choose)。

## 還是不行

[開一張 issue](https://github.com/seeulair/space-visitor-mcp/issues/new/choose)，附上自檢指令的結果、你用的工具與版本。
