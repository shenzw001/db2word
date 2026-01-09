import psycopg2
import psycopg2.extras
import pymysql
import pymysql.cursors

class DBConnector:
    def __init__(self, host, port, database, user, password, db_type='postgresql'):
        self.db_type = db_type
        self.conn_params = {
            "host": host,
            "port": int(port),
            "database": database,
            "user": user,
            "password": password
        }
        self.conn = None

    def connect(self):
        try:
            if self.db_type == 'mysql':
                self.conn = pymysql.connect(
                    host=self.conn_params['host'],
                    port=self.conn_params['port'],
                    user=self.conn_params['user'],
                    password=self.conn_params['password'],
                    database=self.conn_params['database'],
                    cursorclass=pymysql.cursors.DictCursor
                )
            else:
                self.conn = psycopg2.connect(**self.conn_params)
            print(f"Successfully connected to database: {self.conn_params['database']}")
        except Exception as e:
            print(f"Error connecting to database: {e}")
            raise

    def close(self):
        if self.conn:
            self.conn.close()

    def get_tables(self):
        """
        获取public模式下的所有普通表及其注释
        """
        if self.db_type == 'mysql':
            return self._get_tables_mysql()
        else:
            return self._get_tables_postgres()

    def _get_tables_mysql(self):
        query = """
        SELECT 
            TABLE_NAME as table_name, 
            TABLE_COMMENT as table_comment
        FROM 
            INFORMATION_SCHEMA.TABLES 
        WHERE 
            TABLE_SCHEMA = %s;
        """
        try:
            with self.conn.cursor() as cur:
                cur.execute(query, (self.conn_params['database'],))
                return cur.fetchall()
        except Exception as e:
            print(f"Error fetching tables (MySQL): {e}")
            return []

    def _get_tables_postgres(self):
        query = """
        SELECT
            c.relname as table_name,
            obj_description(c.oid) as table_comment
        FROM
            pg_class c
        JOIN
            pg_namespace n ON n.oid = c.relnamespace
        WHERE
            c.relkind = 'r'
            AND n.nspname = 'public'
        ORDER BY
            c.relname;
        """
        try:
            with self.conn.cursor(cursor_factory=psycopg2.extras.DictCursor) as cur:
                cur.execute(query)
                return cur.fetchall()
        except Exception as e:
            print(f"Error fetching tables: {e}")
            return []

    def get_columns(self, table_name):
        """
        获取指定表的列信息
        """
        if self.db_type == 'mysql':
            return self._get_columns_mysql(table_name)
        else:
            return self._get_columns_postgres(table_name)

    def _get_columns_mysql(self, table_name):
        query = """
        SELECT 
            COLUMN_NAME as column_name, 
            COLUMN_TYPE as data_type, 
            IS_NULLABLE as is_nullable, 
            COLUMN_DEFAULT as default_value, 
            COLUMN_COMMENT as comment,
            CASE WHEN COLUMN_KEY = 'PRI' THEN 'YES' ELSE 'NO' END as is_pk
        FROM 
            INFORMATION_SCHEMA.COLUMNS 
        WHERE 
            TABLE_SCHEMA = %s AND TABLE_NAME = %s
        ORDER BY 
            ORDINAL_POSITION;
        """
        try:
            with self.conn.cursor() as cur:
                cur.execute(query, (self.conn_params['database'], table_name))
                return cur.fetchall()
        except Exception as e:
            print(f"Error fetching columns for table {table_name} (MySQL): {e}")
            return []

    def _get_columns_postgres(self, table_name):
        query = """
        SELECT
            a.attname AS column_name,
            format_type(a.atttypid, a.atttypmod) AS data_type,
            CASE WHEN a.attnotnull THEN 'NO' ELSE 'YES' END AS is_nullable,
            pg_get_expr(d.adbin, d.adrelid) AS default_value,
            col_description(a.attrelid, a.attnum) AS comment,
            CASE WHEN pk.contype = 'p' THEN 'YES' ELSE 'NO' END as is_pk
        FROM
            pg_attribute a
        LEFT JOIN
            pg_attrdef d ON a.attrelid = d.adrelid AND a.attnum = d.adnum
        LEFT JOIN (
            SELECT
                con.contype,
                con.conrelid,
                con.conkey[i] as attnum
            FROM
                pg_constraint con,
                generate_series(1, array_length(con.conkey, 1)) i
            WHERE
                con.contype = 'p'
        ) pk ON a.attrelid = pk.conrelid AND a.attnum = pk.attnum
        WHERE
            a.attrelid = %s::regclass
            AND a.attnum > 0
            AND NOT a.attisdropped
        ORDER BY
            a.attnum;
        """
        try:
            with self.conn.cursor(cursor_factory=psycopg2.extras.DictCursor) as cur:
                # 注意：这里需要确保table_name是安全的，或者使用参数化查询（上面已使用%s）
                # 为了防止schema不明确，显式加上 public.
                full_table_name = f"public.{table_name}" 
                cur.execute(query, (full_table_name,))
                return cur.fetchall()
        except Exception as e:
            print(f"Error fetching columns for table {table_name}: {e}")
            return []
