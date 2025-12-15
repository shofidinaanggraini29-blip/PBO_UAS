import pymysql
from pymysql import Error
from typing import Optional

def get_connection() -> Optional[pymysql.connections.Connection]:
    try:
        conn = pymysql.connect(
            host="localhost",
            user="root",
            password="",
            database="perpus_pbo",
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )
        return conn
    except Error as e:
        print(f"❌ Error saat mencoba terhubung ke database: {e}")
        print("Pastikan server MySQL (XAMPP/WAMP) berjalan dan database 'perpus_pbo' sudah ada.")
        return None

if __name__ == '__main__':
    test_conn = get_connection()
    if test_conn:
         print("✅ Koneksi database berhasil!")
         test_conn.close()
    else:
         print("❌ Koneksi database gagal!")