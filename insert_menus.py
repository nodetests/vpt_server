# -*- coding: utf-8 -*-
"""
批量插入菜单数据到数据库
"""

import pymysql
from pymysql.cursors import DictCursor
from config import DB_CONFIG


# 菜单数据
menus_data = [
    {
        "id": 1,
        "path": "/home",
        "name": "Home",
        "title": "首页",
        "icon": "House",
        "children": [
            {"id": 11, "path": "/home", "name": "HomeIndex", "title": "工作台", "icon": ""},
            {"id": 12, "path": "/home/overview", "name": "HomeOverview", "title": "数据总览", "icon": ""}
        ]
    },
    {
        "id": 2,
        "path": "/market",
        "name": "Market",
        "title": "市场分析",
        "icon": "TrendCharts",
        "children": [
            {"id": 21, "path": "/market", "name": "MarketIndex", "title": "分析概览", "icon": ""},
            {"id": 22, "path": "/market/trend", "name": "MarketTrend", "title": "市场趋势", "icon": ""},
            {"id": 23, "path": "/market/report", "name": "MarketReport", "title": "分析报告", "icon": ""}
        ]
    },
    {
        "id": 3,
        "path": "/account",
        "name": "Account",
        "title": "账户管理",
        "icon": "Wallet",
        "children": [
            {"id": 31, "path": "/account", "name": "AccountIndex", "title": "账户概览", "icon": ""},
            {"id": 32, "path": "/account/add", "name": "AccountAdd", "title": "添加账户", "icon": ""},
            {"id": 33, "path": "/account/list", "name": "AccountList", "title": "账户列表", "icon": ""}
        ]
    },
    {
        "id": 4,
        "path": "/user",
        "name": "User",
        "title": "用户管理",
        "icon": "User",
        "children": [
            {"id": 41, "path": "/user", "name": "UserIndex", "title": "用户概览", "icon": ""},
            {"id": 42, "path": "/user/list", "name": "UserList", "title": "用户列表", "icon": ""},
            {"id": 43, "path": "/user/role", "name": "UserRole", "title": "角色管理", "icon": ""}
        ]
    },
    {
        "id": 5,
        "path": "/system",
        "name": "System",
        "title": "系统设置",
        "icon": "Setting",
        "children": [
            {"id": 51, "path": "/system", "name": "SystemIndex", "title": "系统概览", "icon": ""},
            {"id": 52, "path": "/system/basic", "name": "SystemBasic", "title": "基本设置", "icon": ""},
            {"id": 53, "path": "/system/menu", "name": "SystemMenu", "title": "菜单管理", "icon": ""},
            {"id": 54, "path": "/system/log", "name": "SystemLog", "title": "系统日志", "icon": ""}
        ]
    }
]


def insert_menus():
    """批量插入菜单数据"""
    conn = pymysql.connect(
        host=DB_CONFIG['host'],
        port=DB_CONFIG['port'],
        user=DB_CONFIG['user'],
        password=DB_CONFIG['password'],
        database=DB_CONFIG['database'],
        charset=DB_CONFIG['charset']
    )
    
    try:
        with conn.cursor() as cursor:
            # 清空现有数据
            cursor.execute("TRUNCATE TABLE menu_admin")
            print("已清空现有菜单数据")
            
            # 插入一级菜单和二级菜单
            for menu in menus_data:
                # 插入一级菜单
                cursor.execute(
                    """INSERT INTO menu_admin 
                       (id, name, title, path, icon, roleid, rolename, menuid, menunam, children, sort, status) 
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                    (menu['id'], menu['name'], menu['title'], menu['path'], menu['icon'],
                     '', '', 0, '', None, menu['id'], 1)
                )
                
                # 插入子菜单
                if menu.get('children'):
                    for child in menu['children']:
                        cursor.execute(
                            """INSERT INTO menu_admin 
                               (id, name, title, path, icon, roleid, rolename, menuid, menunam, children, sort, status) 
                               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                            (child['id'], child['name'], child['title'], child['path'], child['icon'],
                             '', '', menu['id'], menu['title'], None, child['id'], 1)
                        )
            
            conn.commit()
            print(f"成功插入 {len(menus_data)} 个一级菜单")
            print("菜单数据插入完成！")
            
    except Exception as e:
        conn.rollback()
        print(f"插入失败: {e}")
    finally:
        conn.close()


if __name__ == '__main__':
    insert_menus()
