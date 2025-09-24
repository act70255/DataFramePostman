from sqlalchemy import create_engine
import pandas as pd
import os
import time
import pyodbc

server = 'SSTWDB00021'
db = 'GAIDB'


default_connection_string = f''
class MSSQLDynamicProvider:
    def __init__(self, coneection_string: str = ''):
        # 建立連線引擎
        if coneection_string:
            self.engine = create_engine(coneection_string)
        else:
            self.engine = pyodbc.connect('DRIVER={SQL Server}; SERVER=%s; DATABASE=%s; Trusted_Connection=yes;' %(server, db))
        
        
    def read_dynamic_dataframe(self, select_query: str) -> pd.DataFrame:
        """從 SQLite 讀取 DataFrame"""
        # 防止 SQL 注入，清理資料表名稱
        
        # 自定義 SELECT 查詢

        # query = 'SELECT * FROM your_table WHERE column_name = ?'
        # df = pd.read_sql(query, self.engine, params=(table_name,))
        # df = pd.read_sql(select_query, self.engine)
        # select_query = 'sp_tables'
        df = pd.read_sql(select_query, self.engine)
        print(df)
        return df