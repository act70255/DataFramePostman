# ExportData
import sqlite3
import pandas as pd
import os
import time
from collections import defaultdict

class SQLiteDynamicProvider:
    def __init__(self, db_path:str = ''):
        """
        初始化 SQLite 設定資料庫路徑。
        db_path sample: 'data/database.db'
        """
        #確保資料夾存在
        db_dir = os.path.dirname(db_path)
        if db_dir:  # 如果有指定資料夾路徑
            os.makedirs(db_dir, exist_ok=True)
        self.db_path = db_path
        
    def _get_sqlite_type(self, dtype) -> str:
        """
        將 pandas 資料型態轉換為 SQLite 資料型態。
        
        Args:
            dtype: pandas 欄位的資料型態
            
        Returns:
            str: 對應的 SQLite 資料型態
        """
        if str(dtype).startswith('int'):
            return 'INTEGER'
        elif str(dtype).startswith('float'):
            return 'REAL'
        elif str(dtype).startswith('bool'):
            return 'INTEGER'  # SQLite 使用 0/1 表示布林值
        elif str(dtype).startswith('datetime'):
            return 'TEXT'  # SQLite 沒有專用的 datetime 型態
        else:
            return 'TEXT'
    
    def insert_dynamic_dataframe(self, df:pd.DataFrame, table_name: str):        
        """將 DataFrame 插入SQLite"""
        # 防止 SQL 注入，清理資料表名稱
        table_name = table_name.replace('"', '').replace(';', '')
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # 如果資料表不存在，則建立資料表
                print(f"[{table_name}] 正在建立或更新資料表")
                columns = [(col, self._get_sqlite_type(df[col].dtype)) for col in df.columns]
                column_definitions = ', '.join([f'"{col}" {dtype}' for col, dtype in columns])
                cursor.execute(f'CREATE TABLE IF NOT EXISTS "{table_name}" ({column_definitions})')
                conn.commit()
                
                # 檢查並新增缺少的欄位
                print(f"[{table_name}] 檢查資料表 欄位完整性")
                cursor.execute(f'PRAGMA table_info("{table_name}")')
                existing_columns = {row[1] for row in cursor.fetchall()}
                new_columns = set(df.columns) - existing_columns
                for col in new_columns:
                    dtype = self._get_sqlite_type(df[col].dtype)
                    cursor.execute(f'ALTER TABLE "{table_name}" ADD COLUMN "{col}" {dtype}')
                if new_columns:
                    conn.commit()
                
                # 將 DataFrame 資料插入資料表
                print(f"[{table_name}] 資料表插入資料")
                df.to_sql(table_name, conn, if_exists='append', index=False)
                conn.commit()
                print(f"[{table_name}] 完成匯入資料")
                return True
            
        except (sqlite3.Error, ValueError, Exception) as e:
            print(f"SQLite error: {e}")
            return False

    def read_to_dataframe(self, table_name: str) -> pd.DataFrame:
        """
        從 SQLite 資料庫中讀取指定的資料表，並返回 DataFrame 如果資料表不存在或發生錯誤，返回 None
        """
        try:
            # 驗證輸入參數
            if not table_name or not isinstance(table_name, str):
                raise ValueError("資料表名稱必須是非空字串")
                
            # 防止 SQL 注入，清理資料表名稱
            table_name = table_name.replace('"', '').replace(';', '')
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # 檢查資料表是否存在
                cursor.execute("""
                    SELECT name FROM sqlite_master 
                    WHERE type='table' AND name=?;
                """, (table_name,))
                
                if cursor.fetchone() is None:
                    print(f"資料表 '{table_name}' 不存在")
                    # 使用台灣繁體中文回答
                    return pd.DataFrame()
                
                # 讀取資料表為 DataFrame
                df = pd.read_sql(f'SELECT * FROM "{table_name}"', conn)                
                return df

                # df.to_dict(orient='records') -> list[dict]
                
                # json_data = df.to_json(orient='records', force_ascii=False)
                # json_obj = json.loads(json_data)
                # for each_data in json_obj:
                #     keyword=str(each_data["keyword"]).strip()
        except (sqlite3.Error, ValueError, Exception) as e:
            print(f"發生錯誤: {str(e)}")
            # 使用台灣繁體中文回答
            return pd.DataFrame()

    def read_query_to_dataframe(self, sql_query: str) -> pd.DataFrame:
        """
        執行自定義 SQL 查詢並返回 DataFrame
        """
        try:
            # 驗證輸入參數
            if not sql_query or not isinstance(sql_query, str):
                raise ValueError("SQL 查詢語句必須是非空字串")
            
            # 清理查詢語句，移除前後空白
            sql_query = sql_query.strip()
            
            # 基本的安全檢查，防止危險的操作
            dangerous_keywords = ['DROP', 'DELETE', 'UPDATE', 'INSERT', 'ALTER', 'CREATE', 'TRUNCATE']
            query_upper = sql_query.upper()
            for keyword in dangerous_keywords:
                if keyword in query_upper:
                    raise ValueError(f"不允許執行包含 '{keyword}' 的查詢，僅支援 SELECT 查詢")
            
            with sqlite3.connect(self.db_path) as conn:
                # 執行查詢並返回 DataFrame
                df = pd.read_sql(sql_query, conn)
                return df
                
        except (sqlite3.Error, ValueError, Exception) as e:
            print(f"執行查詢時發生錯誤: {str(e)}")
            # 使用台灣繁體中文回答
            return pd.DataFrame()