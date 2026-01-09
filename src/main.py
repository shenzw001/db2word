import os
import sys
from dotenv import load_dotenv
from db_connector import DBConnector
from doc_generator import DocGenerator

def run_export(host, port, database, user, password, output_file, db_type='postgresql', log_callback=print):
    """
    执行导出逻辑
    :param log_callback: 日志回调函数，接受一个字符串参数
    """
    connector = DBConnector(host, port, database, user, password, db_type)
    generator = DocGenerator()

    try:
        # 1. 连接数据库
        log_callback(f"Connecting to database {database} at {host}:{port}...")
        connector.connect()

        # 2. 获取表列表
        log_callback("Fetching table list...")
        tables = connector.get_tables()
        log_callback(f"Found {len(tables)} tables.")

        if not tables:
             log_callback("No tables found in public schema.")
             return

        # 3. 生成文档
        generator.add_title(f"数据库设计文档 - {database}")

        for i, table in enumerate(tables):
            table_name = table['table_name']
            table_comment = table['table_comment']
            log_callback(f"Processing table {i+1}/{len(tables)}: {table_name}")
            
            columns = connector.get_columns(table_name)
            generator.add_table_section(table_name, table_comment, columns)

        # 4. 保存文件
        generator.save(output_file)
        log_callback(f"Done! Document saved to: {output_file}")

    except Exception as e:
        log_callback(f"Error: {e}")
        raise
    finally:
        connector.close()

def main():
    # 加载环境变量
    load_dotenv()
    
    # 检查配置
    # ... (Keep environment loading for CLI usage if needed, or just default to env vars)
    host = os.getenv('DB_HOST')
    port = os.getenv('DB_PORT')
    database = os.getenv('DB_NAME')
    user = os.getenv('DB_USER')
    password = os.getenv('DB_PASSWORD')
    output_file = os.getenv('OUTPUT_FILE', 'database_schema.docx')
    
    # Simple CLI check
    if not all([host, port, database, user, password]):
        print("Missing environment variables for CLI mode. Please set DB_HOST, DB_PORT, etc.")
        return

    run_export(host, port, database, user, password, output_file)

if __name__ == "__main__":
    main()
