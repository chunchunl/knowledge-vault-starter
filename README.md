# Knowledge Vault Starter

[English](README.en.md)

一套可直接複製的 Markdown-first 知識庫。適合個人學習、開發專案筆記和決策紀錄；不必先購買產品、建立向量資料庫或申請 AI API key。

## 為什麼使用它？

資料累積後最難的往往不是寫筆記，而是找到可信、最新的筆記。這個 starter 提供清楚的資料夾、可複製的筆記模板、相對連結檢查，以及本機可執行的搜尋與索引匯出。

## 3 分鐘開始

1. 在 GitHub 使用 **Use this template**（若按鈕不可用，可下載 ZIP 或 clone）。想放私人真實資料，請建立新的 **Private** repo，確認可見性後才匯入。
2. 用 Obsidian 的「Open folder as vault」，或任何支援 Markdown 的編輯器，打開資料夾。
3. 從 [知識庫入口](notes/README.md) 開始；複製 [筆記模板](templates/note.md)、[決策模板](templates/decision.md) 或 [專案模板](templates/project.md) 到 notes/。

不用安裝 Obsidian 或 Python 也能閱讀與維護 Markdown。Python 工具是選用功能。

## 可選：本機檢查與搜尋

需要 Python 3.10+，不需要額外套件。

```bash
python3 kb.py check
python3 kb.py search "交接 checklist"
python3 kb.py index
python3 -m unittest discover -s tests -v
```

Windows 可將 `python3` 換成 `python` 或 `py -3`。

- `check`：檢查 notes/ 中的相對 Markdown 連結與必要標題，錯誤時 exit 1。
- `search`：離線關鍵字搜尋，回傳來源相對路徑、段落與行號，不會使用 AI 生成答案。
- `index`：產生 `.kb-cache/index.jsonl`。一筆為一個筆記段落，包含 `source`、`heading`、`line_start`、`line_end`、`text`。可自行作為 RAG 原型的匯入素材。

本機關鍵字搜尋是教學型 baseline，**不是語意檢索、向量搜尋或完整 RAG 服務**。此專案沒有 LLM、帳號認證、向量服務或正式部署設定。

## 知識整理方式

```
notes/
  README.md       # 導覽入口
  learning/       # 長期可重用的學習筆記
  projects/       # 專案狀態與下一步
  decisions/      # 已做的決策、理由與取捨
templates/       # 可複製的 Markdown 格式
kb.py            # 本機工具
tests/           # 工具測試
.kb-cache/       # 可重建索引，不進 Git
```

範例資料均為虛構的「社群活動規劃」情境。正式筆記請區分已確認、待查證和歷史內容；一個事實只維護在一處，其他筆記用連結取用。

## 隱私與安全

- 此公開模板只包含通用結構與虛構資料，不以任何私人知識庫作為來源。
- 請勿把真實個資、公司文件、API keys、密碼或未核准的原始附件 commit 至公開 repo。使用私有 repo 或離線保存真實資料；Git ignore 不是存取控制。
- 工具僅讀取 notes/ 下的 Markdown，不跟隨符號連結、不呼叫網路，索引檔預設忽略。
- 在將索引交給任何 AI 或第三方服務之前，使用者仍應自行檢查內容與授權。本工具不是 DLP 或權限系統。

## License

MIT，歡迎使用、修改、分享。如果有改善建議，歡迎開 issue 或 PR。
