# 我的手帳 2027

鋼筆手繪風的電子手帳：每日、週、月、季、年度願景、Side project、點子庫、閱讀紀錄和名詞。

## 檔案

- `src/index.src.html`：網站原始碼，改版面和功能改這裡
- `src/terms.py`：每天的金融與科技名詞
- `src/holidays.py`：2027 年的假日
- `docs/`：GitHub Pages 用的網站、插畫和圖示
- `artifact/`：Claude 用的版本
- `build.py`：把名詞和假日填進網站
- `tests/test_site.py`：用模擬資料測試的腳本

## 產生網站

```
python3 build.py
```

## 測試

```
pip install playwright
playwright install chromium
python3 tests/test_site.py
```

如果要用已經安裝的 Chrome，設定環境變數 `CHROME` 為它的路徑。

## 資料存在哪裡

這個 repo 只有程式碼。日記、目標和照片不在這裡。

在 GitHub Pages 上，內容只存在那台裝置的瀏覽器裡，不會同步，也沒有照片和「請 Claude 幫忙」。用「搜尋與備份」裡的搬家檔，可以把文字帶到另一個網址或裝置。
