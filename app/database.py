# -*- coding: utf-8 -*-
"""
数据库工具模块 - 提供MySQL数据库连接和操作
"""

import pymysql
from pymysql.cursors import DictCursor
from config import DB_CONFIG


def get_connection():
    """
    获取数据库连接
    返回: MySQL连接对象
    """
    return pymysql.connect(
        host=DB_CONFIG['host'],
        port=DB_CONFIG['port'],
        user=DB_CONFIG['user'],
        password=DB_CONFIG['password'],
        database=DB_CONFIG['database'],
        charset=DB_CONFIG['charset'],
        cursorclass=DictCursor
    )
