# -*- coding: utf-8 -*-
"""
检查菜单数据
"""

import pymysql
from config import DB_CONFIG

conn = pymysql.connect(
    host=DB_CONFIG['host'],
    port=DB_CONFIG['port'],
    user=DB_CONFIG['user'],
    password=DB_CONFIG['password'],
    database=DB_CONFIG['database'],
    charset=DB_CONFIG['charset']
)

try:
    with conn.cursor(pymysql.cursors.DictCursor) as cursor:
        cursor.execute("SELECT id, name, title, menuid FROM menu_admin ORDER BY id")
        menus = cursor.fetchall()
        for m in menus:
            print(f"id: {m['id']}, name: {m['name']}, title: {m['title']}, menuid: {m['menuid']}")
finally:
    conn.close()
