import pandas as pd
import psycopg2 as pg
from config import db_name, user, password, host, path_to_data, dataset_name, file_name


class CSVToPostgresLoader:
    def __init__(self, db_name, user, password, host, path_to_data, dataset_name, file_name):
        self.db_name = db_name
        self.user = user
        self.password = password
        self.host = host
        self.path_to_data = path_to_data
        self.dataset_name = dataset_name
        self.file_name = file_name
        self.clean_data_table = self._clean_table_name(file_name)
        self.conn = None
        self.cursor = None

    def _clean_table_name(self, name):
        """Очищает имя таблицы от специальных символов."""
        return name.lower().replace(" ", "") \
                        .replace("?", "") \
                        .replace("-", "_") \
                        .replace(r"/", "_") \
                        .replace("\\", "_") \
                        .replace("%", "") \
                        .replace(")", "") \
                        .replace(r"(", "") \
                        .replace("$", "")

    def _clean_column_names(self, df):
        """Очищает имена столбцов от специальных символов."""
        df.columns = [
            x.lower().replace(" ", "") \
                     .replace("?", "") \
                     .replace("-", "_") \
                     .replace(r"/", "_") \
                     .replace("\\", "_") \
                     .replace("%", "") \
                     .replace(")", "") \
                     .replace(r"(", "") \
                     .replace("$", "")
            for x in df.columns
        ]
        return df

    def _get_sql_column_types(self, df):
        """Определяет типы данных для SQL на основе типов данных в DataFrame."""
        replacements = {
            'float64': 'decimal',
            'object': 'varchar',
            'int64': 'bigint',
            'datetime64': 'timestamp',
            'timedelta64[ns]': 'varchar',
            'bool': 'boolean'
        }
        return ", ".join(f"{col} {replacements[str(dtype)]}" for col, dtype in df.dtypes.items())

    def _connect_to_db(self):
        """Подключается к базе данных PostgreSQL."""
        conn_string = f"host={self.host} dbname='{self.db_name}' user='{self.user}' password='{self.password}'"
        try:
            self.conn = pg.connect(conn_string)
            self.cursor = self.conn.cursor()
            print("Connection successful!")
        except Exception as e:
            print(f"Connection unsuccessful: {e}")
            raise

    def _create_table(self):
        """Создает таблицу в PostgreSQL."""
        self.cursor.execute(f"DROP TABLE IF EXISTS {self.clean_data_table}")
        col_str = self._get_sql_column_types(self.df)
        self.cursor.execute(f"CREATE TABLE {self.clean_data_table} ({col_str})")
        print(f"Table {self.clean_data_table} created.")

    def _load_data_to_db(self):
        """Загружает данные из CSV в таблицу PostgreSQL."""
        try:
            with open(f'{self.clean_data_table}.csv', 'r', encoding='utf-8') as my_file:
                print('File opened in memory')
                SQL_STATEMENT = f"""
                COPY {self.clean_data_table} FROM STDIN WITH
                CSV
                HEADER
                DELIMITER AS ','
                """
                self.cursor.copy_expert(sql=SQL_STATEMENT, file=my_file)
                print('File copied to db')
        except Exception as e:
            print(f"Error during file copy: {e}")
            self.conn.rollback()
            raise
        else:
            self.cursor.execute(f'GRANT SELECT ON TABLE {self.clean_data_table} TO PUBLIC')
            self.conn.commit()

    def load_csv_to_postgres(self):
        """Основной метод для загрузки данных из CSV в PostgreSQL."""
        try:
            # Чтение CSV-файла
            try:
                self.df = pd.read_csv(f'{self.path_to_data}{self.dataset_name}.csv', encoding='utf-8')
            except UnicodeDecodeError:
                self.df = pd.read_csv(f'{self.path_to_data}{self.dataset_name}.csv', encoding='windows-1251')

            self.df = self._clean_column_names(self.df)

            if 'district' in self.df.columns:
                self.df['district'] = self.df['district'].str.replace(r'\s*район\s*', '', case=False, regex=True)

            self._connect_to_db()

            self._create_table()

            self.df.to_csv(f'{self.clean_data_table}.csv', header=self.df.columns, index=False, encoding='utf-8')

            self._load_data_to_db()

            print(f'Table {self.clean_data_table} imported to db completed')

        except Exception as e:
            print(f"An error occurred: {e}")
        finally:
            if self.cursor:
                self.cursor.close()
            if self.conn:
                self.conn.close()
            print("Database connection closed.")


if __name__ == "__main__":
    loader = CSVToPostgresLoader(db_name, user, password, host, path_to_data, dataset_name, file_name)
    loader.load_csv_to_postgres()