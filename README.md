# 我的手帳 2027

鋼筆手繪風的電子手帳：每日、週、月、季、年度願景、Side project、點子庫、閱讀紀錄和名詞。

## 檔案

- `src/index.src.html`：網站原始碼，改版面和功能改這裡
- `src/terms.py`：每天的金融與科技名詞
- `src/holidays.py`：2027 年的假日
- `docs/`：GitHub Pages 用的網站、插畫和圖示
- `artifact/`：Claude 用的版本
- `build.py`：把名詞和假日填進網站
- `src/tiles.py`：畫 12 個時間類別的手繪花紋
- `tests/`：用模擬資料測試的腳本，`test_timer.py` 測計時，`test_guide.py` 測前導

## 產生網站

```
python3 build.py
```

## 測試

```
pip install playwright
playwright install chromium
python3 tests/test_site.py
python3 tests/test_pages.py
python3 tests/test_timer.py
python3 tests/test_guide.py
```

如果要用已經安裝的 Chrome，設定環境變數 `CHROME` 為它的路徑。

## 資料存在哪裡

這個 repo 只有程式碼。日記、目標和照片不在這裡。

在 GitHub Pages 上，內容先存在那台裝置的瀏覽器裡。註冊、登入後，會存到手帳自己的 Supabase 專案（設定在 `build.py` 的 `DB`），手機和電腦會同步。這個版本沒有「請 Claude 幫忙」。

第一次使用前，要在 Supabase 的 SQL Editor 執行一次 `sql/planner.sql`。每個帳號只讀得到自己的手帳。

`docs/vendor/supabase.js` 是 supabase-js 2.121.0（MIT 授權）。
