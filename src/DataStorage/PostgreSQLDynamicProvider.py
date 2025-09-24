# PostgreSQL Dynamic Provider
import pandas as pd
import os
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.exc import SQLAlchemyError
from urllib.parse import quote_plus

class PostgreSQLDynamicProvider:
    def __init__(self, connection_string: str = '', host: str = 'localhost',
                 port: int = 5432, database: str = '', username: str = '',
                 password: str = ''):
        """
        初始化 PostgreSQL 連線設定。

        Args:
            connection_string: 完整的 PostgreSQL 連線字串
            host: 主機位址 (預設: localhost)
            port: 連接埠 (預設: 5432)
            database: 資料庫名稱
            username: 使用者名稱
            password: 密碼
        """
        try:
            if connection_string:
                self.engine = create_engine(connection_string)
            else:
                # 建立連線字串
                encoded_password = quote_plus(password) if password else ''
                if encoded_password:
                    self.connection_string = f"postgresql://{username}:{encoded_password}@{host}:{port}/{database}"
                else:
                    self.connection_string = f"postgresql://{username}@{host}:{port}/{database}"
                self.engine = create_engine(self.connection_string)

            # 測試連線
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            print("PostgreSQL 連線成功建立")

        except SQLAlchemyError as e:
            print(f"PostgreSQL 連線失敗: {str(e)}")
            raise

    def _get_postgresql_type(self, dtype) -> str:
        """
        將 pandas 資料型態轉換為 PostgreSQL 資料型態。

        Args:
            dtype: pandas 欄位的資料型態

        Returns:
            str: 對應的 PostgreSQL 資料型態
        """
        dtype_str = str(dtype).lower()

        if 'int8' in dtype_str:
            return 'SMALLINT'
        elif 'int16' in dtype_str:
            return 'SMALLINT'
        elif 'int32' in dtype_str or 'int64' in dtype_str or dtype_str.startswith('int'):
            return 'BIGINT'
        elif 'float32' in dtype_str:
            return 'REAL'
        elif 'float64' in dtype_str or dtype_str.startswith('float'):
            return 'DOUBLE PRECISION'
        elif 'bool' in dtype_str:
            return 'BOOLEAN'
        elif 'datetime' in dtype_str:
            return 'TIMESTAMP'
        elif 'date' in dtype_str:
            return 'DATE'
        elif 'object' in dtype_str or 'string' in dtype_str:
            return 'TEXT'
        else:
            return 'TEXT'

    def insert_dynamic_dataframe(self, df: pd.DataFrame, table_name: str, schema: str = 'public'):
        """
        將 DataFrame 動態插入 PostgreSQL 資料表。

        Args:
            df: 要插入的 DataFrame
            table_name: 目標資料表名稱
            schema: 結構描述名稱 (預設: public)

        Returns:
            bool: 成功返回 True，失敗返回 False
        """
        # 清理資料表名稱，防止 SQL 注入
        table_name = table_name.replace('"', '').replace(';', '').replace('--', '')
        schema = schema.replace('"', '').replace(';', '').replace('--', '')

        try:
            with self.engine.connect() as conn:
                # 取得現有的資料表檢查器
                inspector = inspect(self.engine)

                # 檢查資料表是否存在
                table_exists = inspector.has_table(table_name, schema=schema)

                if not table_exists:
                    # 建立資料表
                    print(f"[{schema}.{table_name}] 正在建立資料表")
                    columns = [(col, self._get_postgresql_type(df[col].dtype)) for col in df.columns]
                    column_definitions = ', '.join([f'"{col}" {dtype}' for col, dtype in columns])

                    create_table_sql = f'CREATE TABLE "{schema}"."{table_name}" ({column_definitions})'
                    conn.execute(text(create_table_sql))
                    conn.commit()
                else:
                    # 檢查並新增缺少的欄位
                    print(f"[{schema}.{table_name}] 檢查資料表欄位完整性")
                    existing_columns = inspector.get_columns(table_name, schema=schema)
                    existing_column_names = {col['name'] for col in existing_columns}
                    new_columns = set(df.columns) - existing_column_names

                    for col in new_columns:
                        dtype = self._get_postgresql_type(df[col].dtype)
                        alter_sql = f'ALTER TABLE "{schema}"."{table_name}" ADD COLUMN "{col}" {dtype}'
                        conn.execute(text(alter_sql))

                    if new_columns:
                        conn.commit()
                        print(f"[{schema}.{table_name}] 新增了 {len(new_columns)} 個欄位")

                # 將 DataFrame 資料插入資料表
                print(f"[{schema}.{table_name}] 開始插入資料 ({len(df)} 筆記錄)")
                df.to_sql(table_name, conn, schema=schema, if_exists='append',
                         index=False, method='multi')
                conn.commit()
                print(f"[{schema}.{table_name}] 完成資料插入")
                return True

        except (SQLAlchemyError, Exception) as e:
            print(f"PostgreSQL 錯誤: {str(e)}")
            return False

    def read_to_dataframe(self, table_name: str, schema: str = 'public') -> pd.DataFrame:
        """
        從 PostgreSQL 資料庫中讀取指定的資料表，並返回 DataFrame。
        如果資料表不存在或發生錯誤，返回空的 DataFrame。

        Args:
            table_name: 資料表名稱
            schema: 結構描述名稱 (預設: public)

        Returns:
            pd.DataFrame: 查詢結果的 DataFrame
        """
        try:
            # 驗證輸入參數
            if not table_name or not isinstance(table_name, str):
                raise ValueError("資料表名稱必須是非空字串")

            # 清理資料表名稱，防止 SQL 注入
            table_name = table_name.replace('"', '').replace(';', '').replace('--', '')
            schema = schema.replace('"', '').replace(';', '').replace('--', '')

            with self.engine.connect() as conn:
                # 檢查資料表是否存在
                inspector = inspect(self.engine)
                if not inspector.has_table(table_name, schema=schema):
                    print(f"資料表 '{schema}.{table_name}' 不存在")
                    return pd.DataFrame()

                # 讀取資料表為 DataFrame
                query = f'SELECT * FROM "{schema}"."{table_name}"'
                df = pd.read_sql(query, conn)
                print(f"成功讀取 {len(df)} 筆記錄從 {schema}.{table_name}")
                return df

        except (SQLAlchemyError, ValueError, Exception) as e:
            print(f"讀取資料時發生錯誤: {str(e)}")
            return pd.DataFrame()

    def read_query_to_dataframe(self, sql_query: str) -> pd.DataFrame:
        """
        執行自定義 SQL 查詢並返回 DataFrame。

        Args:
            sql_query: 要執行的 SQL 查詢語句

        Returns:
            pd.DataFrame: 查詢結果的 DataFrame
        """
        try:
            # 驗證輸入參數
            if not sql_query or not isinstance(sql_query, str):
                raise ValueError("SQL 查詢語句必須是非空字串")

            # 清理查詢語句，移除前後空白
            sql_query = sql_query.strip()

            # 基本的安全檢查，防止危險的操作
            dangerous_keywords = ['DROP', 'DELETE', 'UPDATE', 'INSERT', 'ALTER',
                                'CREATE', 'TRUNCATE', 'GRANT', 'REVOKE']
            query_upper = sql_query.upper()
            for keyword in dangerous_keywords:
                if keyword in query_upper:
                    raise ValueError(f"不允許執行包含 '{keyword}' 的查詢，僅支援 SELECT 查詢")

            with self.engine.connect() as conn:
                # 執行查詢並返回 DataFrame
                df = pd.read_sql(sql_query, conn)
                print(f"自定義查詢成功執行，返回 {len(df)} 筆記錄")
                return df

        except (SQLAlchemyError, ValueError, Exception) as e:
            print(f"執行查詢時發生錯誤: {str(e)}")
            return pd.DataFrame()

    def list_tables(self, schema: str = 'public') -> list:
        """
        列出指定結構描述中的所有資料表。

        Args:
            schema: 結構描述名稱 (預設: public)

        Returns:
            list: 資料表名稱列表
        """
        try:
            inspector = inspect(self.engine)
            tables = inspector.get_table_names(schema=schema)
            return tables
        except SQLAlchemyError as e:
            print(f"列出資料表時發生錯誤: {str(e)}")
            return []

    def get_table_info(self, table_name: str, schema: str = 'public') -> dict:
        """
        取得資料表的詳細資訊。

        Args:
            table_name: 資料表名稱
            schema: 結構描述名稱 (預設: public)

        Returns:
            dict: 包含欄位資訊的字典
        """
        try:
            inspector = inspect(self.engine)
            if not inspector.has_table(table_name, schema=schema):
                return {}

            columns = inspector.get_columns(table_name, schema=schema)
            return {
                'table_name': table_name,
                'schema': schema,
                'columns': columns
            }
        except SQLAlchemyError as e:
            print(f"取得資料表資訊時發生錯誤: {str(e)}")
            return {}

    def insert_dataframe_direct(self, df: pd.DataFrame, table_name: str, schema: str = 'public') -> bool:
        """
        直接將 DataFrame 插入 PostgreSQL 資料表，不檢查欄位相符性。
        使用前請確保 DataFrame 欄位與目標資料表相符。

        Args:
            df: 要插入的 DataFrame
            table_name: 目標資料表名稱
            schema: 結構描述名稱 (預設: public)
            if_exists: 資料表存在時的處理方式 ('fail', 'replace', 'append')

        Returns:
            bool: 成功返回 True，失敗返回 False
        """
        # 清理資料表名稱，防止 SQL 注入
        table_name = table_name.replace('"', '').replace(';', '').replace('--', '')
        schema = schema.replace('"', '').replace(';', '').replace('--', '')

        try:
            with self.engine.connect() as conn:
                print(f"[{schema}.{table_name}] 開始直接插入資料 ({len(df)} 筆記錄)")

                # 直接使用 pandas 的 to_sql 方法插入資料
                df.to_sql(table_name, conn, schema=schema, if_exists='append',
                         index=False, method='multi')
                conn.commit()

                print(f"[{schema}.{table_name}] 完成直接資料插入")
                return True

        except (SQLAlchemyError, Exception) as e:
            print(f"直接插入 PostgreSQL 資料時發生錯誤: {str(e)}")
            return False

    def close(self):
        """關閉資料庫連線。"""
        try:
            self.engine.dispose()
            print("PostgreSQL 連線已關閉")
        except Exception as e:
            print(f"關閉連線時發生錯誤: {str(e)}")