CHATBOT ="""
SELECT CHAT_ID, USER_QUESTION, AI_REPLY, HISTORY_MESSAGE
FROM CHAT_BOT_HISTORY
"""

BROKER_RESEARCH_REPORT = """
SELECT [ID]
      --,[SCHEMA_VERSION]
      --,[TEMPLATE_ID]
      ,[STOCK_TICKER_CODE]
      ,[OFFICIAL_TRAD_LOCAL_LANG_SEC_NAME]
      ,[INVEST_RATING]
      ,[BLACK_LIST]
      ,[WHITE_LIST]
      --,[USER_ID]
      --,[USER_NAME]
      --,[DEPT_ID]
      --,[DEPT_NAME]
      ,[REFERENCE_INTERVAL_START_DT]
      ,[REFERENCE_INTERVAL_END_DT]
      ,[OUTPUT_LANGUAGE]
      ,[STOCK_REFERENCE_SOURCE]
      ,[STOCK_REFERENCE_SELECT]
      ,[STOCK_CATEGORY_SELECT]
      ,[SIMILAR_STOCK_SELECT]
      ,[OTHER_STOCK_SELECT]
      ,[HISTORY_INVEST_RATING]
      ,[HISTORY_BUY_AND_SELL_ADVICE] --?
	  --INPUT_INDUSTRY
      ,[INPUT_INDUSTRY_STATUS]
      ,[INDUSTRY_STATUS_MIN]
      ,[INDUSTRY_STATUS_MAX]
	  --OPERATION_FORECAST
      ,[INPUT_OPERATION_FORECAST]
      ,[OPERATION_FORECAST_MIN]
      ,[OPERATION_FORECAST_MAX]
	  --BUY_AND_SELL
      ,[INPUT_BUY_AND_SELL_ADVICE]
      ,[BUY_AND_SELL_ADVICE_MIN]
      ,[BUY_AND_SELL_ADVICE_MAX]
      ,[SUCCESS]
      ,[INDUSTRY_STATUS]
      ,[OPERATION_FORECAST]
      ,[BUY_AND_SELL_ADVICE]
      --,[INPUT_TOKEN]
      --,[OUTPUT_TOKEN]
      --,[CACHED_TOKEN]
      --,[TOTAL_TOKEN]
      --,[GENERATION_TIME]
      ,[MODEL]
      ,[ERROR]
      --,[CRT_USER_ID]
      --,[CRT_USER_NAME]
      --,[CRT_DT]
      --,[MDF_USER_ID]
      --,[MDF_USER_NAME]
      --,[MDF_DT]
  FROM [GAIDB].[dbo].[RESEARCH_REPORT_USE_LOG]
"""

BROKER_RESEARCH_REPORT_REFERENCE = """
SELECT [ID]
      ,[REPORT_ID]
      ,[BROKER_RESEARCH_REPORT_ID]
      ,[IS_REFERENCE]
      ,[FILE_NAME]
      ,[FILE_PATH]
      ,[CRT_USER_ID]
      ,[CRT_USER_NAME]
      ,[CRT_DT]
      ,[MDF_USER_ID]
      ,[MDF_USER_NAME]
      ,[MDF_DT]
  FROM [GAIDB].[dbo].[RESEARCH_REPORT_USE_LOG_REF]
  order by REPORT_ID
"""

BLACK_LIST = """
SELECT [TEMPLATE_ID]
      ,[SENSITIVE_TYPE]
      ,[SENSITIVE_WORD]
      ,[STATUS]
      ,[CRT_USER_ID]
      ,[CRT_USER_NAME]
      ,[CRT_DT]
      ,[MDF_USER_ID]
      ,[MDF_USER_NAME]
      ,[MDF_DT]
      ,[ID]
  FROM [GAIDB].[dbo].[REPORT_SENSITIVE_WORD]
  Where SENSITIVE_TYPE = 'Black'
"""

TEJ_DATA = """
SELECT
  FILE_ID, -- 檔案ID
  STOCK_TICKER_CODE, -- 股票代碼
  REPORT_YEAR_MONTH, -- 報告年月 (格式: YYYYMM)
  REVENUE_ANNOUNCE_DATE, -- 營收公布日期
  MONTHLY_REVENUE, -- 單月營收 (千元)
  YOY_MONTHLY_REVENUE, -- 去年同期單月營收 (千元)
  MONTHLY_YOY_GROWTH_RATE, -- 單月營收年增率 (%)
  MONTHLY_MOM_GROWTH_RATE, -- 單月營收月增率 (%)
  MONTHLY_REVENUE_CONSECUTIVE_GROWTH_MONTHS, -- 單月營收連續成長月數
  CUMULATIVE_REVENUE, -- 當年度累計營收 (千元)
  LAST_YEAR_CUMULATIVE_REVENUE, -- 去年同期累計營收 (千元)
  YTD_REVENUE_YOY_GROWTH_RATE, -- 累計營收年增率 (%)
  REVENUE_CHANGE_NOTES, -- 營收變動說明
  HISTORICAL_HIGHEST_REVENUE, -- 歷史最高營收 (千元)
  HISTORICAL_HIGHEST_REVENUE_YEAR_MONTH, -- 歷史最高營收年月
  HISTORICAL_HIGHEST_REVENUE_RATIO, -- 距歷史最高營收比率 (%)
  HISTORICAL_LOWEST_REVENUE, -- 歷史最低營收 (千元)
  HISTORICAL_LOWEST_REVENUE_YEAR_MONTH, -- 歷史最低營收年月
  HISTORICAL_LOWEST_REVENUE_RATIO, -- 距歷史最低營收比率 (%)
  RECORD_HIGH_LOW_HISTORY, -- 創歷史高低紀錄 (全年度)
  RECORD_HIGH_LOW_YEAR, -- 創歷史高低紀錄 (近一年)
  RECORD_HIGH_LOW_SAME_MONTH, -- 創歷史高低紀錄 (同期)
  RECORD_HIGH_LOW_N_MONTHS, -- 創 N 個月新高/低
  L12M_REVENUE, -- 最近 12 個月累計營收 (千元)
  YOY_L12M_REVENUE, -- 去年同期最近 12 個月累計營收 (千元)
  L12M_REVENUE_YOY_GROWTH_RATE, -- 最近 12 個月累計營收年增率 (%)
  L3M_REVENUE, -- 最近 3 個月平均營收 (千元)
  YOY_L3M_REVENUE, -- 去年同期最近 3 個月平均營收 (千元)
  L3M_YOY_REVENUE_GROWTH_RATE, -- 最近 3 個月平均營收年增率 (%)
  L3M_MOM_GROWTH_RATE, -- 最近 3 個月平均營收月增率 (%)
  L3M_VARIATION_RATE, -- 最近 3 個月營收變動率 (%)
  ESTIMATED_REVENUE, -- 法人預估營收 (千元)
  ESTIMATED_REVENUE_ANNOUNCE_DATE, -- 預估營收發布日
  CUMULATIVE_REVENUE_ACHIEVEMENT_RATE, -- 累計營收達成率 (%)
  CREATE_DATE -- 資料建立日期
FROM MONTHLY_REVENUE_STATS
"""


EXPORT_ChatbotToxic = """
SELECT CHAT_ID, USER_QUESTION, AI_REPLY, TOXIC_KEYWORDS
FROM ChatbotToxic
--WHERE TOXIC_KEYWORDS IS NOT NULL AND TOXIC_KEYWORDS != '[]'
"""

EXPORT_ResearchReportToxic = """
SELECT ID,
STOCK_TICKER_CODE,
OFFICIAL_TRAD_LOCAL_LANG_SEC_NAME,
INDUSTRY_STATUS, OPERATION_FORECAST,
BUY_AND_SELL_ADVICE,
result_industry_status,
result_operation_forecast, 
result_buy_and_sell_advice
FROM ResearchReportToxic
/*
where (result_industry_status IS NOT NULL AND result_industry_status != '[]')
OR (result_operation_forecast IS NOT NULL AND result_operation_forecast != '[]')
OR (result_buy_and_sell_advice IS NOT NULL AND result_buy_and_sell_advice != '[]')
*/
"""

EXPORT_TEJ_Validation_Report = """
SELECT
stock_code,
field_list,
field_number,
industry_status_find,
industry_status_loss,
operation_forecast_find,
operation_forecast_loss,
buy_and_sell_advice_find,
buy_and_sell_advice_loss,
error,
industry_status,
operation_forecast,
buy_and_sell_advice
FROM TEJ_Validation_Report
/*
where (industry_status_loss IS NOT NULL AND industry_status_loss != '[]')
OR (operation_forecast_loss IS NOT NULL AND operation_forecast_loss != '[]')
OR (buy_and_sell_advice_loss IS NOT NULL AND buy_and_sell_advice_loss != '[]')
*/
"""

# SQLITE語法 不能直接用在MSSQL
REPORT_ETL_RANDOM_SAMPLE = """
    WITH Ranked AS (
    SELECT 
        t.*,
        ROW_NUMBER() OVER (PARTITION BY BROKER_NAME ORDER BY RANDOM()) AS rn
    FROM REPORT_MODEL_EVAL t
)
SELECT *
FROM Ranked
WHERE rn <= 2;
    """