# -*- coding: utf-8 -*-
"""
菜单管理模块 - 处理菜单的增删改查
"""

# Flask框架 - 用于创建Web应用和API
from flask import Blueprint, request, jsonify

# 系统路径操作 - 用于处理文件路径
import sys
import os

# 将上级目录添加到Python路径，以便导入database模块
# print(os.path.dirname(os.path.dirname(os.path.abspath(__file__))) ,'=========')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入数据库连接函数
from app.database import get_connection

# 创建蓝图 - 用于模块化路由，类似路由前缀
menu_bp = Blueprint('menu', __name__)


@menu_bp.route('/menu/list', methods=['GET'])
def get_menus():
    """
    获取所有菜单列表（查询）- 返回树形结构
    """
    try:
        # 获取数据库连接
        conn = get_connection()
        try:
            # 使用字典游标，返回键值对形式的查询结果
            with conn.cursor() as cursor:
                # 查询所有菜单，按sort和id排序
                cursor.execute("SELECT * FROM menu_admin ORDER BY sort, id")
                menus = cursor.fetchall()
                
                # 构建树形结构
                menu_map = {}
                root_menus = []
                # print(menus,'=========')
                for menu in menus:
                    # 确保id和menuid是整数类型
                    menu_id = int(menu['id'])
                    menuid = int(menu['menuid']) if menu['menuid'] is not None else 0
                    
                    menu_map[menu_id] = {
                        'id': menu_id,
                        'name': menu['name'],
                        'title': menu['title'],
                        'path': menu['path'],
                        'icon': menu['icon'],
                        'roleid': menu['roleid'],
                        'rolename': menu['rolename'],
                        'menuid': menuid,
                        'menuname': menu['menuname'],
                        'sort': menu['sort'],
                        'status': menu['status'],
                        'children': []
                    }
                
                # 构建父子关系
                for menu_id, menu in menu_map.items():
                    menuid = menu['menuid']
                    if menuid == 0:
                        root_menus.append(menu)
                    elif menuid in menu_map:
                        menu_map[menuid]['children'].append(menu)
                
                # 返回JSON响应
                return jsonify({"code": 200, "msg": "success", "data": root_menus})
        finally:
            conn.close()
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"code": 500, "msg": f"获取菜单失败: {str(e)}"}), 500


@menu_bp.route('/menu/add', methods=['POST'])
def add_menu():
    """
    添加菜单（增）
    请求参数: {"name": "xxx", "title": "xxx", "path": "xxx", "icon": "xxx", "roleid": "xxx", "rolename": "xxx", "menuid": 0, "menuname": "xxx", "sort": 0}
    """
    try:
        # 获取前端传来的JSON数据
        data = request.get_json()
        
        # 参数校验
        if not data or 'name' not in data or 'title' not in data:
            return jsonify({"code": 400, "msg": "请输入菜单标识名和标题"}), 400
        
        # 提取参数
        name = data.get('name')
        title = data.get('title')
        path = data.get('path', '')
        icon = data.get('icon', '')
        roleid = data.get('roleid', '')
        rolename = data.get('rolename', '')
        menuid = data.get('menuid', 0)
        menuname = data.get('menuname', '')
        sort = data.get('sort', 0)
        
        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                # 插入数据
                cursor.execute(
                    "INSERT INTO menu_admin (name, title, path, icon, roleid, rolename, menuid, menuname, sort) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
                    (name, title, path, icon, roleid, rolename, menuid, menuname, sort)
                )
                # 提交事务
                conn.commit()
                return jsonify({"code": 200, "msg": "添加成功", "data": {"id": cursor.lastrowid}})
        finally:
            conn.close()
    except Exception as e:
        return jsonify({"code": 500, "msg": f"添加失败: {str(e)}"}), 500


@menu_bp.route('/menu/update', methods=['POST'])
def update_menu():
    """
    更新菜单（改）- 通过POST请求传参，id在body中
    请求参数: {"id": 1, "name": "xxx", "title": "xxx", ...}
    """
    try:
        data = request.get_json()
        
        if not data or 'id' not in data:
            return jsonify({"code": 400, "msg": "请传入菜单ID"}), 400
        
        menu_id = data.pop('id')  # 取出id，剩余字段用于更新
        
        if not data:
            return jsonify({"code": 400, "msg": "没有要更新的字段"}), 400
        
        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                updates = []
                params = []
                
                # 动态构建更新语句
                if 'name' in data:
                    updates.append("name = %s")
                    params.append(data['name'])
                if 'title' in data:
                    updates.append("title = %s")
                    params.append(data['title'])
                if 'path' in data:
                    updates.append("path = %s")
                    params.append(data['path'])
                if 'icon' in data:
                    updates.append("icon = %s")
                    params.append(data['icon'])
                if 'roleid' in data:
                    updates.append("roleid = %s")
                    params.append(data['roleid'])
                if 'rolename' in data:
                    updates.append("rolename = %s")
                    params.append(data['rolename'])
                if 'menuid' in data:
                    updates.append("menuid = %s")
                    params.append(data['menuid'])
                if 'menuname' in data:
                    updates.append("menuname = %s")
                    params.append(data['menuname'])
                if 'sort' in data:
                    updates.append("sort = %s")
                    params.append(data['sort'])
                if 'status' in data:
                    updates.append("status = %s")
                    params.append(data['status'])
                
                if not updates:
                    return jsonify({"code": 400, "msg": "没有要更新的字段"}), 400
                
                # 添加ID到参数列表
                params.append(menu_id)
                # 执行更新
                sql = f"UPDATE menu_admin SET {', '.join(updates)} WHERE id = %s"
                cursor.execute(sql, params)
                conn.commit()
                
                if cursor.rowcount > 0:
                    return jsonify({"code": 200, "msg": "更新成功"})
                else:
                    return jsonify({"code": 404, "msg": "菜单不存在"}), 404
        finally:
            conn.close()
    except Exception as e:
        return jsonify({"code": 500, "msg": f"更新失败: {str(e)}"}), 500


@menu_bp.route('/menu/delete', methods=['POST'])
def delete_menu():
    """
    删除菜单（删）- 通过POST请求传参
    请求参数: {"id": 1}
    """
    try:
        data = request.get_json()
        
        if not data or 'id' not in data:
            return jsonify({"code": 400, "msg": "请传入菜单ID"}), 400
        
        menu_id = data.get('id')
        
        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("DELETE FROM menu_admin WHERE id = %s", (menu_id,))
                conn.commit()
                
                if cursor.rowcount > 0:
                    return jsonify({"code": 200, "msg": "删除成功"})
                else:
                    return jsonify({"code": 404, "msg": "菜单不存在"}), 404
        finally:
            conn.close()
    except Exception as e:
        return jsonify({"code": 500, "msg": f"删除失败: {str(e)}"}), 500
