# 我的手帳 2027

鋼筆手繪風的電子手帳：每日、週、月、季、年度願景、Side project、點子庫、閱讀紀錄和名詞。

## 檔案

- `src/index.src.html`：網站原始碼，改版面和功能改這裡
- `src/terms.py`：每天的金融與科技名詞
- `src/holidays.py`：2027 年的假日
- `site/`：產生好的網站和插畫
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

這個 repo 只有程式碼。日記、目標和照片存在 Claude 的 artifact 裡，不在這裡。

同步、照片、備份下載和「請 Claude 幫忙」都靠 Claude artifact 提供。直接用瀏覽器打開 `site/index.html`，文字只會存在那台裝置。
