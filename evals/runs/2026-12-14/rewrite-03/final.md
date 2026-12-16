# Siftlet 安裝說明（v2.4.1）

Siftlet 是用來過濾系統日誌的命令列工具，支援 Linux 與 macOS。本工具目前為測試版，使用上遇到問題請回報至 <siftlet-team@example.org>。

## 安裝前準備

- 請先確認電腦已安裝 Python 3.11 以上的版本。
- 公司配發的電腦如果沒有管理員權限，請先向資訊組申請安裝許可。

## 安裝步驟

1. 下載安裝檔：<https://downloads.example.org/siftlet/siftlet-2.4.1.tar.gz>
2. 解壓縮後，在終端機執行：

   ```bash
   pip install ./siftlet-2.4.1
   ```

3. 把設定檔 `sieve.toml` 放到家目錄的 `.config/siftlet/` 資料夾裡。
4. 執行以下指令，確認是否安裝成功：

   ```bash
   siftlet --check
   ```

   安裝成功時，螢幕上會顯示「OK: 3 rules loaded」。

## 疑難排解

若出現「ModuleNotFoundError」，代表 Python 版本不相容，請升級 Python 後重新安裝。

## 自訂規則

預設規則檔只包含 3 條規則，如需自訂規則，請參考 <https://docs.example.org/siftlet/rules>。
