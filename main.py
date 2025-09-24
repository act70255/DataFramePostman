from src.DataStorage.PostgreSQLDynamicProvider import PostgreSQLDynamicProvider
from src.DataStorage.ExcelDynamicProvider import ExcelDynamicProvider
from src.Service.KeywordImportService import KeywordImportService

def main():
    # PostgreSQL 連接設定
    print("正在連接 PostgreSQL 資料庫...")
    postgreSQL = PostgreSQLDynamicProvider(
        host="localhost",
        port=9876,
        username="suser",
        password="x962.x96xk7",
        database="postgres"
    )

    # 讀取 Excel 資料
    print("正在讀取 Excel 檔案...")
    excel = ExcelDynamicProvider(file_path="Resource/keyword_0915.xlsx")

    try:
        # 建立 KeywordImportService 實例
        keyword_service = KeywordImportService(postgreSQL, excel)

        # 執行關鍵字匯入
        # success1 = keyword_service.import_keywords(sheet_name="關鍵字")
        # print(f"關鍵字匯入結果: {'成功' if success1 else '失敗'}")
        
        # 執行排除關鍵字匯入
        success2 = keyword_service.import_ignore_keywords(sheet_name="排除關鍵字")
        print(f"排除關鍵字匯入結果: {'成功' if success2 else '失敗'}")

        # 執行優先關鍵字匯入
        success3 = keyword_service.import_priority_keyword(sheet_name="優先關鍵字")
        print(f"優先關鍵字匯入結果: {'成功' if success3 else '失敗'}")

        # 關閉連線
        postgreSQL.close()

    except FileNotFoundError:
        print("錯誤：找不到檔案 'Resource/keyword_0915.xlsx'")
        print("請確認檔案路徑是否正確")
    except Exception as e:
        print(f"執行過程中發生錯誤: {str(e)}")
        if 'postgreSQL' in locals() and postgreSQL is not None:
            postgreSQL.close()


if __name__ == "__main__":
    main()
