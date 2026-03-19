# -*- coding: utf-8 -*-
"""
配置文件 - 存放数据库连接和应用配置
"""

# MySQL数据库配置
DB_CONFIG = {
    'host': 'localhost',      # 数据库地址，localhost表示本机
    'port': 3306,             # MySQL默认端口
    'user': 'root',           # 数据库用户名
    'password': '123456',     # 数据库密码
    'database': 'py',  # 要使用的数据库名
    'charset': 'utf8mb4'      # 字符编码，支持中文
}

# Flask配置
SECRET_KEY = 'your-secret-key-change-in-production'  # 用于会话加密，生产环境请修改
DEBUG = True  # 调试模式，开发时设为True
