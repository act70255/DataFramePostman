import pandas as pd
import os
from typing import Optional, Union, List

class ExcelDynamicProvider:
    def __init__(self, file_path: str = ''):
        """
        初始化 Excel 動態提供者
        
        Args:
            file_path (str): Excel 檔案路徑
        """
        self.file_path = file_path
        
    def read_dynamic_dataframe(self, 
                             file_path: Optional[str] = None,
                             sheet_name: Union[str, int, List[str]] = 0,
                             header: Optional[int] = 0,
                             usecols: Optional[Union[str, List[str]]] = None,
                             skiprows: Optional[int] = None,
                             nrows: Optional[int] = None) -> pd.DataFrame:
        """
        從 Excel 檔案讀取 DataFrame
        
        Args:
            file_path (str, optional): Excel 檔案路徑，若未提供則使用初始化時的路徑
            sheet_name (str/int/list, optional): 工作表名稱或索引，預設為第一個工作表
            header (int, optional): 標題列位置，預設為第一列
            usecols (str/list, optional): 要讀取的欄位
            skiprows (int, optional): 跳過的列數
            nrows (int, optional): 要讀取的列數
        """
        # 確定要使用的檔案路徑
        target_file_path = file_path if file_path else self.file_path
        
        # 檢查檔案是否存在
        if not os.path.exists(target_file_path):
            raise FileNotFoundError(f"找不到檔案: {target_file_path}")
        
        # 檢查檔案副檔名
        file_extension = os.path.splitext(target_file_path)[1].lower()
        if file_extension not in ['.xlsx', '.xls', '.xlsm']:
            raise ValueError(f"不支援的檔案格式: {file_extension}")
        
        try:
            # 讀取 Excel 檔案
            df = pd.read_excel(
                target_file_path,
                sheet_name=sheet_name,
                header=header,
                usecols=usecols,
                skiprows=skiprows,
                nrows=nrows,
                engine='openpyxl' if file_extension in ['.xlsx', '.xlsm'] else 'xlrd'
            )
            
            # 使用台灣繁體中文回答
            if isinstance(df, dict):
                # 回傳第一個 DataFrame
                return next(iter(df.values()))
            return df
            
        except Exception as e:
            raise ValueError(f"讀取 Excel 檔案時發生錯誤: {str(e)}")