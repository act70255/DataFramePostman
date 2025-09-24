from src.DataStorage.PostgreSQLDynamicProvider import PostgreSQLDynamicProvider
from src.DataStorage.ExcelDynamicProvider import ExcelDynamicProvider
import pandas as pd

class KeywordImportService:
    def __init__(self, postgresql_provider: PostgreSQLDynamicProvider, excel_provider: ExcelDynamicProvider):
        self.postgresql_provider = postgresql_provider
        self.excel_provider = excel_provider

    def import_keywords(self, sheet_name: str = "關鍵字"):
        """
        從 Excel 檔案匯入關鍵字資料到資料庫

        Args:
            sheet_name: Excel 工作表名稱 (預設: "關鍵字")

        Returns:
            bool: 匯入成功返回 True，失敗返回 False
        """
        try:
            # 讀取 Excel 資料
            print("正在讀取 Excel 檔案...")
            df = self.excel_provider.read_dynamic_dataframe(sheet_name=sheet_name)

            print(f"成功讀取 {len(df)} 筆關鍵字資料")
            print("資料預覽:")
            print(df.head())

            # 檢查必要欄位
            required_columns = ['關鍵字', 'HIS關鍵字', '中台關鍵字']
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                print(f"錯誤：Excel 檔案缺少必要欄位: {missing_columns}")
                print(f"現有欄位: {list(df.columns)}")
                return False

            # 移除空白列
            df_clean = df.dropna(how='all')
            print(f"清理後剩餘 {len(df_clean)} 筆有效資料")

            # 插入資料到資料庫
            print("開始處理資料並插入到資料庫...")

            # 開始事務處理
            # 取得現有資料表的最大 ID
            print("檢查現有資料表的最大 ID...")

            # 查詢 his_treatment 最大 ID
            his_max_id_query = "SELECT COALESCE(MAX(id), 0) as max_id FROM his_treatment"
            his_max_result = self.postgresql_provider.read_query_to_dataframe(his_max_id_query)
            his_max_id = his_max_result['max_id'].iloc[0] if not his_max_result.empty else 0

            # 查詢 middleplatform_treatment 最大 ID
            middleplatform_max_id_query = "SELECT COALESCE(MAX(id), 0) as max_id FROM middleplatform_treatment"
            middleplatform_max_result = self.postgresql_provider.read_query_to_dataframe(middleplatform_max_id_query)
            middleplatform_max_id = middleplatform_max_result['max_id'].iloc[0] if not middleplatform_max_result.empty else 0

            # 查詢 treatment_keyword 最大 ID
            treatment_keyword_max_id_query = "SELECT COALESCE(MAX(id), 0) as max_id FROM treatment_keyword"
            treatment_keyword_max_result = self.postgresql_provider.read_query_to_dataframe(treatment_keyword_max_id_query)
            treatment_keyword_max_id = treatment_keyword_max_result['max_id'].iloc[0] if not treatment_keyword_max_result.empty else 0

            # 準備 his_treatment 資料
            his_keywords = df_clean['HIS關鍵字'].dropna().unique()
            his_keywords = [kw for kw in his_keywords if str(kw).strip() != '']

            his_treatment_df = pd.DataFrame()
            if len(his_keywords) > 0:
                his_treatment_df['id'] = range(his_max_id + 1, his_max_id + len(his_keywords) + 1)
                his_treatment_df['keyword'] = his_keywords

            print(f"準備插入 {len(his_treatment_df)} 筆 HIS治療關鍵字")
            if len(his_treatment_df) > 0:
                success = self.postgresql_provider.insert_dataframe_direct(his_treatment_df, 'his_treatment')
                if not success:
                    raise Exception("插入 his_treatment 失敗")

            # 準備 middleplatform_treatment 資料
            middleplatform_keywords = df_clean['中台關鍵字'].dropna().unique()
            middleplatform_keywords = [kw for kw in middleplatform_keywords if str(kw).strip() != '']

            middleplatform_treatment_df = pd.DataFrame()
            if len(middleplatform_keywords) > 0:
                middleplatform_treatment_df['id'] = range(middleplatform_max_id + 1, middleplatform_max_id + len(middleplatform_keywords) + 1)
                middleplatform_treatment_df['keyword'] = middleplatform_keywords

            print(f"準備插入 {len(middleplatform_treatment_df)} 筆中台治療關鍵字")
            if len(middleplatform_treatment_df) > 0:
                success = self.postgresql_provider.insert_dataframe_direct(middleplatform_treatment_df, 'middleplatform_treatment')
                if not success:
                    raise Exception("插入 middleplatform_treatment 失敗")

            # 取得插入後的 ID 對應關係
            print("查詢插入後的 ID 對應關係...")
            his_id_mapping = {}
            middleplatform_id_mapping = {}

            # 查詢 his_treatment ID
            his_query = "SELECT id, keyword FROM his_treatment"
            his_result_df = self.postgresql_provider.read_query_to_dataframe(his_query)
            if not his_result_df.empty:
                for _, row in his_result_df.iterrows():
                    his_id_mapping[row['keyword']] = row['id']

            # 查詢 middleplatform_treatment ID
            middleplatform_query = "SELECT id, keyword FROM middleplatform_treatment"
            middleplatform_result_df = self.postgresql_provider.read_query_to_dataframe(middleplatform_query)
            if not middleplatform_result_df.empty:
                for _, row in middleplatform_result_df.iterrows():
                    middleplatform_id_mapping[row['keyword']] = row['id']

            # 準備 treatment_keyword 資料
            treatment_keyword_data = []
            for _, row in df_clean.iterrows():
                if pd.notna(row['關鍵字']) and str(row['關鍵字']).strip():
                    keyword = str(row['關鍵字']).strip()

                    # 取得對應的外鍵 ID
                    his_treatment_id = None
                    middleplatform_treatment_id = None

                    if pd.notna(row['HIS關鍵字']) and str(row['HIS關鍵字']).strip():
                        his_keyword = str(row['HIS關鍵字']).strip()
                        his_treatment_id = his_id_mapping.get(his_keyword)

                    if pd.notna(row['中台關鍵字']) and str(row['中台關鍵字']).strip():
                        middleplatform_keyword = str(row['中台關鍵字']).strip()
                        middleplatform_treatment_id = middleplatform_id_mapping.get(middleplatform_keyword)

                    treatment_keyword_data.append({
                        'keyword': keyword,
                        'his_treatment_id': his_treatment_id,
                        'middleplatform_treatment_id': middleplatform_treatment_id
                    })

            # 建立 treatment_keyword DataFrame
            treatment_keyword_df = pd.DataFrame(treatment_keyword_data)

            # 為 treatment_keyword 添加 ID
            if len(treatment_keyword_df) > 0:
                treatment_keyword_df['id'] = range(treatment_keyword_max_id + 1, treatment_keyword_max_id + len(treatment_keyword_df) + 1)
                # 重新排列欄位順序
                treatment_keyword_df = treatment_keyword_df[['id', 'keyword', 'his_treatment_id', 'middleplatform_treatment_id']]

            print(f"準備插入 {len(treatment_keyword_df)} 筆治療關鍵字對應關係")
            if len(treatment_keyword_df) > 0:
                success = self.postgresql_provider.insert_dataframe_direct(treatment_keyword_df, 'treatment_keyword')
                if not success:
                    raise Exception("插入 treatment_keyword 失敗")

            print("所有資料插入完成！")
            print(f"- his_treatment: {len(his_treatment_df)} 筆")
            print(f"- middleplatform_treatment: {len(middleplatform_treatment_df)} 筆")
            print(f"- treatment_keyword: {len(treatment_keyword_df)} 筆")

            return True

        except Exception as e:
            print(f"資料插入過程中發生錯誤: {str(e)}")
            print("請檢查資料庫連線和資料格式")
            return False

    def import_ignore_keywords(self, sheet_name: str = "排除關鍵字"):
        """
        從 Excel 檔案匯入排除關鍵字資料到資料庫

        Args:
            sheet_name: Excel 工作表名稱 (預設: "排除關鍵字")

        Returns:
            bool: 匯入成功返回 True，失敗返回 False
        """
        try:
            # 讀取 Excel 資料
            print("正在讀取排除關鍵字 Excel 工作表...")
            df = self.excel_provider.read_dynamic_dataframe(sheet_name=sheet_name)

            print(f"成功讀取 {len(df)} 筆排除關鍵字資料")
            print("資料預覽:")
            print(df.head())

            # 檢查必要欄位
            required_columns = ['排除的關鍵字']
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                print(f"錯誤：Excel 檔案缺少必要欄位: {missing_columns}")
                print(f"現有欄位: {list(df.columns)}")
                return False

            # 移除空白列
            df_clean = df.dropna(how='all')
            print(f"清理後剩餘 {len(df_clean)} 筆有效資料")

            # 插入資料到資料庫
            print("開始處理排除關鍵字資料並插入到資料庫...")

            # 取得現有資料表的最大 ID
            print("檢查 ignore_keyword 資料表的最大 ID...")
            ignore_keyword_max_id_query = "SELECT COALESCE(MAX(id), 0) as max_id FROM ignore_keyword"
            ignore_keyword_max_result = self.postgresql_provider.read_query_to_dataframe(ignore_keyword_max_id_query)
            ignore_keyword_max_id = ignore_keyword_max_result['max_id'].iloc[0] if not ignore_keyword_max_result.empty else 0

            # 準備 ignore_keyword 資料
            ignore_keywords = df_clean['排除的關鍵字'].dropna().unique()
            ignore_keywords = [kw for kw in ignore_keywords if str(kw).strip() != '']

            ignore_keyword_df = pd.DataFrame()
            if len(ignore_keywords) > 0:
                ignore_keyword_df['id'] = range(ignore_keyword_max_id + 1, ignore_keyword_max_id + len(ignore_keywords) + 1)
                ignore_keyword_df['keyword'] = ignore_keywords

            print(f"準備插入 {len(ignore_keyword_df)} 筆排除關鍵字")
            if len(ignore_keyword_df) > 0:
                success = self.postgresql_provider.insert_dataframe_direct(ignore_keyword_df, 'ignore_keyword')
                if not success:
                    raise Exception("插入 ignore_keyword 失敗")

                print("排除關鍵字資料插入完成！")
                print(f"- ignore_keyword: {len(ignore_keyword_df)} 筆")
            else:
                print("沒有有效的排除關鍵字資料需要插入")

            return True

        except Exception as e:
            print(f"排除關鍵字資料插入過程中發生錯誤: {str(e)}")
            print("請檢查資料庫連線和資料格式")
            return False

    def import_priority_keyword(self, sheet_name: str = "優先關鍵字"):
        """
        從 Excel 檔案匯入優先關鍵字資料到資料庫

        Args:
            sheet_name: Excel 工作表名稱 (預設: "優先關鍵字")

        Returns:
            bool: 匯入成功返回 True，失敗返回 False
        """
        try:
            # 讀取 Excel 資料
            print("正在讀取優先關鍵字 Excel 工作表...")
            df = self.excel_provider.read_dynamic_dataframe(sheet_name=sheet_name)

            print(f"成功讀取 {len(df)} 筆優先關鍵字資料")
            print("資料預覽:")
            print(df.head())

            # 檢查必要欄位
            required_columns = ['優先關鍵字', '遇到優先則忽略的關鍵字']
            missing_columns = [col for col in required_columns if col not in df.columns]
            if missing_columns:
                print(f"錯誤：Excel 檔案缺少必要欄位: {missing_columns}")
                print(f"現有欄位: {list(df.columns)}")
                return False

            # 移除空白列
            df_clean = df.dropna(how='all')
            print(f"清理後剩餘 {len(df_clean)} 筆有效資料")

            # 插入資料到資料庫
            print("開始處理優先關鍵字資料並插入到資料庫...")

            # 取得現有資料表的最大 ID
            print("檢查 priority_keyword 資料表的最大 ID...")
            priority_keyword_max_id_query = "SELECT COALESCE(MAX(id), 0) as max_id FROM priority_keyword"
            priority_keyword_max_result = self.postgresql_provider.read_query_to_dataframe(priority_keyword_max_id_query)
            priority_keyword_max_id = priority_keyword_max_result['max_id'].iloc[0] if not priority_keyword_max_result.empty else 0

            # 準備 priority_keyword 資料
            priority_keyword_data = []
            for _, row in df_clean.iterrows():
                if pd.notna(row['優先關鍵字']) and str(row['優先關鍵字']).strip():
                    keyword = str(row['優先關鍵字']).strip()

                    # 處理忽略關鍵字，如果為空則設為空字串
                    ignore_keywords = ""
                    if pd.notna(row['遇到優先則忽略的關鍵字']):
                        ignore_keywords = str(row['遇到優先則忽略的關鍵字']).strip()

                    priority_keyword_data.append({
                        'keyword': keyword,
                        'ignore_keywords': ignore_keywords
                    })

            # 建立 priority_keyword DataFrame
            priority_keyword_df = pd.DataFrame(priority_keyword_data)

            # 為 priority_keyword 添加 ID
            if len(priority_keyword_df) > 0:
                priority_keyword_df['id'] = range(priority_keyword_max_id + 1, priority_keyword_max_id + len(priority_keyword_df) + 1)
                # 重新排列欄位順序
                priority_keyword_df = priority_keyword_df[['id', 'keyword', 'ignore_keywords']]

            print(f"準備插入 {len(priority_keyword_df)} 筆優先關鍵字")
            if len(priority_keyword_df) > 0:
                success = self.postgresql_provider.insert_dataframe_direct(priority_keyword_df, 'priority_keyword')
                if not success:
                    raise Exception("插入 priority_keyword 失敗")

                print("優先關鍵字資料插入完成！")
                print(f"- priority_keyword: {len(priority_keyword_df)} 筆")
            else:
                print("沒有有效的優先關鍵字資料需要插入")

            return True

        except Exception as e:
            print(f"優先關鍵字資料插入過程中發生錯誤: {str(e)}")
            print("請檢查資料庫連線和資料格式")
            return False