# fifi-exam

國八女兒的段考複習網站（GitHub Pages）。家長說繁體中文；**先問清楚再動手**。

新增或修改題庫前，先讀 `tools/README.md`：網站結構、新增單元的標準流程（`tools/mkunit.py` → `tools/check.py` → commit／push）、
資料來源位置、各科頁面能力差異，以及期末考（三段）待辦。

**整站加密**：clone 後先 `FIFI_PW=密碼 python3 tools/crypt.py unlock`（密碼問家長），改完 commit 前一定要 `FIFI_PW=密碼 python3 tools/crypt.py lock`。頁面原始碼是各科 `app.html`。詳見 `tools/README.md` 開頭。
