# ExportData
import sqlite3
import pandas as pd
import os
import time
from collections import defaultdict

class SQLiteHandler:
    """處理 SQLite 資料庫操作的類"""
    def __init__(self, db_path):
        self.db_path = db_path
        self.create_table()
    
    def create_table(self):
        """創建 validation_results 表格"""
        # 建立或開啟資料庫
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS validation_results (
                    md_folder TEXT,
                    md_file_name TEXT,
                    md_segment TEXT,
                    precision REAL,
                    recall REAL,
                    f1 REAL,
                    matched_segment TEXT,
                    fp_elements TEXT,
                    fn_elements TEXT
                )
            ''')
            # 創建 log 表格
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS log (
                    file_folder TEXT,
                    file_name TEXT,
                    segment_count INTEGER,
                    time_usage REAL,
                    score_text REAL,
                    score_ocr REAL,
                    score_azureocr REAL
                )
            ''')
            conn.commit()
            print(f"已創建或確認資料表於 {self.db_path}")

    def insert_results(self, results):
        """插入結果到資料庫"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.executemany('''
                INSERT INTO validation_results (
                    md_folder, md_file_name, md_segment, precision,
                    recall, f1, matched_segment, fp_elements, fn_elements
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', [
                (
                    result['檔案路徑'], result['檔案資訊'], result['md字段'], result['precision'],
                    result['recall'], result['f1'], result['比較字段'], result['fp元素'], result['fn元素']
                ) for result in results
            ])
            conn.commit()
            print(f"已插入 {len(results)} 條記錄到資料庫")
            
    def insert_log(self, file_folder: str, file_name: str, segment_count: int, time_usage: float, score_text: float, score_ocr: float, score_azureocr: float = 0.0):
        """插入日誌到 log 表格"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO log (file_folder, file_name, segment_count, time_usage, score_text, score_ocr, score_azureocr)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (file_folder, file_name, segment_count, time_usage, score_text, score_ocr, score_azureocr))
            conn.commit()
            
    def export_to_excel(self, output_dir):
        """從 SQLite 資料庫導出數據到 Excel 文件，按 md_folder 和 md_file_name 分組"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                query = "SELECT * FROM validation_results"
                df = pd.read_sql_query(query, conn)
            
            if df.empty:
                print("資料庫中沒有數據，無法生成 Excel 文件")
                return
            
            if not os.path.exists(output_dir):
                os.makedirs(output_dir)
                print(f"已創建輸出資料夾: {output_dir}")
            
            grouped = df.groupby(['md_folder', 'md_file_name'])
            for (md_folder, md_file_name), group in grouped:
                excel_filename = f"{md_folder}_{md_file_name}.xlsx"
                excel_path = os.path.join(output_dir, excel_filename)
                group.to_excel(excel_path, index=False, engine='openpyxl')
                print(f"已生成 Excel 文件: {excel_path}")
            
            print(f"共生成 {len(grouped)} 個 Excel 文件")
        
        except Exception as e:
            print(f"生成 Excel 文件時發生錯誤: {e}")
    
    # def export_to_summary_excel(self, output_dir: str) -> None:
    def export_to_summary_excel(self, output_dir: str, source_folder_path: str) -> None:
        """從 SQLite 資料庫導出總結數據到 Excel 文件，包含總表和按 md_folder 分組的明細表"""
        try:
            file_stats_df = self.count_md_pdf_files(source_folder_path)
            with sqlite3.connect(self.db_path) as conn:
                # 查詢總表數據
                summary_query = """
                    SELECT
                        md_folder,
                        SUM(LENGTH(md_segment) * precision) / SUM(LENGTH(md_segment)) AS precision,
                        SUM(LENGTH(md_segment) * recall) / SUM(LENGTH(md_segment)) AS recall,
                        SUM(LENGTH(md_segment) * f1) / SUM(LENGTH(md_segment)) AS f1
                    FROM
                        validation_results
                    GROUP BY
                        md_folder
                """
                summary_df = pd.read_sql_query(summary_query, conn)
                
                if summary_df.empty:
                    print("資料庫中沒有數據，無法生成 Excel 文件")
                    return
                
                # 創建輸出目錄
                if not os.path.exists(output_dir):
                    os.makedirs(output_dir)
                    print(f"已創建輸出資料夾: {output_dir}")
                
                # 創建 Excel writer
                excel_path = os.path.join(output_dir, "summary_report.xlsx")
                with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
                    # 寫入總表
                    summary_df.to_excel(writer, sheet_name="總表", index=False)
                    print("已生成總表")
                    # 寫入檔案統計表
                    file_stats_df.to_excel(writer, sheet_name="檔案統計", index=False)
                    print("已生成檔案統計表")
                    
                    # 歷遍每個 md_folder 並創建對應分頁
                    for md_folder in summary_df['md_folder']:
                        detail_query = """
                            SELECT
                                md_folder,
                                md_file_name,
                                SUM(LENGTH(md_segment) * precision) / SUM(LENGTH(md_segment)) AS precision,
                                SUM(LENGTH(md_segment) * recall) / SUM(LENGTH(md_segment)) AS recall,
                                SUM(LENGTH(md_segment) * f1) / SUM(LENGTH(md_segment)) AS f1
                            FROM
                                validation_results
                            WHERE md_folder = ?
                            GROUP BY
                                md_folder,
                                md_file_name
                        """
                        detail_df = pd.read_sql_query(detail_query, conn, params=(md_folder,))
                        # 確保工作表名稱有效（移除無效字符並限制長度）
                        sheet_name = md_folder[:31].replace('/', '_').replace('\\', '_')
                        detail_df.to_excel(writer, sheet_name=sheet_name, index=False)
                        print(f"已生成 {sheet_name} 分頁")
                
                print(f"已生成 Excel 文件: {excel_path}")
        
        except Exception as e:
            print(f"生成總結 Excel 文件時發生錯誤: {e}")
    
    def count_md_pdf_files(self, folder_path: str):
        """計算指定資料夾中每個子資料夾內的 .md 和 .pdf 檔案數量"""
        try:
            # 初始化計數字典
            folder_counts = defaultdict(lambda: {'md': 0, 'pdf': 0})
            
            # 遍歷資料夾
            for root, _, files in os.walk(folder_path):
                relative_path = os.path.relpath(root, folder_path)
                for file in files:
                    if file.endswith('.md'):
                        folder_counts[relative_path]['md'] += 1
                    elif file.endswith('.pdf'):
                        folder_counts[relative_path]['pdf'] += 1
            file_stats = [{
                    'folder': folder,
                    'md數': counts['md'],
                    'pdf數': counts['pdf']
                } for folder, counts in folder_counts.items()]
            file_stats_df = pd.DataFrame(file_stats)
            print(file_stats_df)
            return file_stats_df
            
        except Exception as e:
            print(f"處理檔案時發生錯誤: {e}")
            return defaultdict(lambda: {'md': 0, 'pdf': 0})
    
    def export_query(self, query: str, file_name: str = '', output_dir: str = 'output') -> None:
        """
        將 SQLite 查詢結果輸出到 Excel 文件
        
        Args:
            sqlite_db_path (str): SQLite 資料庫文件路徑
            query (str): SQL 查詢語句
            output_dir (str): 輸出目錄，預設為 'output'
        """
        try:
            if not os.path.exists(output_dir):
                os.makedirs(output_dir)
                print(f"已創建輸出資料夾: {output_dir}")
            
            if not file_name:
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                file_name = f"QueryResult_{timestamp}.xlsx"
            
            with sqlite3.connect(self.db_path) as conn:
                df = pd.read_sql_query(query, conn)
            
            if df.empty:
                print("查詢結果為空，無法生成 Excel 文件")
                return
            
            excel_path = os.path.join(output_dir, file_name)
            df.to_excel(excel_path, index=False, engine='openpyxl')
            print(f"已生成 Excel 文件: {excel_path}")
        
        except Exception as e:
            print(f"生成 Excel 文件時發生錯誤: {e}")