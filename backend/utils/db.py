import pymysql

def get_db_connection():
    return pymysql.connect(
        host='localhost',
        user='root',
        password='',
        database='tentang_jogja_db',
        cursorclass=pymysql.cursors.DictCursor
    )