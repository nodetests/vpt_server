# -*- coding: utf-8 -*-
"""
测试树形结构构建
"""

# 模拟数据库数据
menus = [
    {'id': 1, 'name': 'Home', 'title': '首页', 'menuid': 0},
    {'id': 2, 'name': 'Market', 'title': '市场分析', 'menuid': 0},
    {'id': 3, 'name': 'Account', 'title': '账户管理', 'menuid': 0},
    {'id': 4, 'name': 'User', 'title': '用户管理', 'menuid': 0},
    {'id': 5, 'name': 'System', 'title': '系统设置', 'menuid': 0},
    {'id': 11, 'name': 'HomeIndex', 'title': '工作台', 'menuid': 1},
    {'id': 12, 'name': 'HomeOverview', 'title': '数据总览', 'menuid': 1},
    {'id': 21, 'name': 'MarketIndex', 'title': '分析概览', 'menuid': 2},
    {'id': 22, 'name': 'MarketTrend', 'title': '市场趋势', 'menuid': 2},
    {'id': 23, 'name': 'MarketReport', 'title': '分析报告', 'menuid': 2},
    {'id': 32, 'name': 'AccountAdd', 'title': '添加账户', 'menuid': 3},
    {'id': 33, 'name': 'AccountList', 'title': '账户列表', 'menuid': 3},
    {'id': 41, 'name': 'UserIndex', 'title': '用户概览', 'menuid': 4},
    {'id': 42, 'name': 'UserList', 'title': '用户列表', 'menuid': 4},
    {'id': 43, 'name': 'UserRole', 'title': '角色管理', 'menuid': 4},
    {'id': 51, 'name': 'SystemIndex', 'title': '系统概览', 'menuid': 5},
    {'id': 52, 'name': 'SystemBasic', 'title': '基本设置', 'menuid': 5},
    {'id': 53, 'name': 'SystemMenu', 'title': '菜单管理', 'menuid': 5},
    {'id': 54, 'name': 'SystemLog', 'title': '系统日志', 'menuid': 5},
]

import json

menu_map = {}
root_menus = []

for menu in menus:
    menu_id = menu['id']
    menu_map[menu_id] = {
        'id': menu['id'],
        'name': menu['name'],
        'title': menu['title'],
        'menuid': menu['menuid'],
        'children': []
    }

for menu_id, menu in menu_map.items():
    menuid = menu['menuid']
    print(f"处理: id={menu_id}, menuid={menuid}, type={type(menu_id)}")
    if menuid == 0:
        root_menus.append(menu)
        print(f"  -> 添加到根菜单")
    elif menuid in menu_map:
        menu_map[menuid]['children'].append(menu)
        print(f"  -> 添加到 {menuid} 的children")

print(json.dumps(root_menus, ensure_ascii=False, indent=2))
