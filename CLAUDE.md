# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 專案概述

DataFramePostman 是一個數據處理工具，專門設計用於處理多種資料來源的 DataFrame 操作。專案支援 PostgreSQL、MSSQL 和 Excel 文件的動態資料處理。

## 專案架構

專案使用模組化設計，主要結構如下：

### 核心模組架構
- `src/DataStorage/` - 資料儲存和處理核心模組
  - `PostgreSQLDynamicProvider.py` - PostgreSQL 資料庫操作類，支援動態建表、資料插入、查詢等功能
  - `MSSQLDynamicProvider.py` - MSSQL 資料庫操作類，處理 SQL Server 連接和查詢
  - `ExcelDynamicProvider.py` - Excel 檔案處理類，支援多種格式 (.xlsx, .xls, .xlsm)
  - `SQLiteHandler.py` 和 `SQLiteDynamicProvider.py` - SQLite 相關處理
  - `SelectQuery.py` - 預定義的 SQL 查詢語句集合，包含各種業務查詢模板

### 設計模式
所有 Provider 類別遵循相同的介面設計：
- `read_dynamic_dataframe()` - 讀取資料並轉換為 DataFrame
- `insert_dynamic_dataframe()` - 將 DataFrame 插入資料庫（資料庫提供者）
- 錯誤處理和安全性檢查內建於各個模組

## 開發環境設置

### 依賴管理
- 使用 `uv` 作為套件管理工具
- 主要依賴：`psycopg2>=2.9.10`（PostgreSQL 連接器）
- Python 版本要求：`>=3.11`

### 常用命令
```bash
# 安裝依賴
uv sync

# 執行主程式
uv run main.py

# 建立虛擬環境（如果需要）
uv venv
```

## 資料庫連接配置

### PostgreSQL
- 支援連接字串和個別參數兩種配置方式
- 自動處理連接字串中的特殊字符編碼
- 內建連接測試和錯誤處理

### MSSQL
- 預設使用 Windows 認證連接 SSTWDB00021 服務器
- 連接 GAIDB 資料庫
- 支援自定義連接字串

### Excel
- 支援 .xlsx, .xls, .xlsm 格式
- 智能選擇適當的引擎 (openpyxl/xlrd)
- 支援工作表選擇、欄位篩選等進階功能

## 安全注意事項

所有資料庫提供者都實作了基本的 SQL 注入防護：
- 資料表名稱清理
- 危險關鍵字檢查（在 PostgreSQL Provider 中）
- 參數化查詢支援

## 程式碼風格規範

- 變數和函數命名：英文
- 註解和文檔字串：繁體中文
- 錯誤訊息：繁體中文
- 遵循 Python PEP 8 標準

## 測試和除錯

目前專案尚未包含正式的測試框架。建議在開發時：
1. 直接執行 `python main.py` 進行基本功能測試
2. 確保資料庫連接配置正確
3. 驗證各個 Provider 類別的基本功能