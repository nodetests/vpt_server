# -*- coding: utf-8 -*-
"""
用户管理模块 - 处理用户数据的增删改查
"""

# Flask框架 - 用于创建Web应用和API
from flask import Blueprint, request, jsonify

# 系统路径操作
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入数据库连接函数
from app.database import get_connection

# 创建蓝图
user_bp = Blueprint('user', __name__)


@user_bp.route('/user/list', methods=['GET'])
def get_users():
    """
    获取所有用户列表（查询）
    """
    try:
        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT userid, username, roleid, rolename, mark FROM user_admin ORDER BY userid")
                users = cursor.fetchall()
                return jsonify({"code": 200, "msg": "success", "data": users})
        finally:
            conn.close()
    except Exception as e:
        return jsonify({"code": 500, "msg": f"获取用户失败: {str(e)}"}), 500


@user_bp.route('/user/add', methods=['POST'])
def add_user():
    """
    添加用户（增）
    请求参数: {"username": "xxx", "roleid": 1, "rolename": "xxx", "mark": "xxx"}
    """
    try:
        data = request.get_json()
        
        if not data or 'username' not in data:
            return jsonify({"code": 400, "msg": "请输入用户名"}), 400
        
        username = data.get('username')
        roleid = data.get('roleid')
        rolename = data.get('rolename', '')
        mark = data.get('mark', '')
        
        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO user_admin (username, roleid, rolename, mark) VALUES (%s, %s, %s, %s)",
                    (username, roleid, rolename, mark)
                )
                conn.commit()
                return jsonify({"code": 200, "msg": "添加成功", "data": {"userid": cursor.lastrowid}})
        except Exception as e:
            conn.rollback()
            return jsonify({"code": 500, "msg": f"添加失败: {str(e)}"}), 500
        finally:
            conn.close()
    except Exception as e:
        return jsonify({"code": 500, "msg": f"添加失败: {str(e)}"}), 500


@user_bp.route('/user/update', methods=['POST'])
def update_user():
    """
    更新用户（改）
    请求参数: {"userid": 1, "username": "xxx", "roleid": 1, "rolename": "xxx", "mark": "xxx"}
    """
    try:
        data = request.get_json()
        
        if not data or 'userid' not in data:
            return jsonify({"code": 400, "msg": "请传入用户ID"}), 400
        
        user_id = data.pop('userid')
        
        if not data:
            return jsonify({"code": 400, "msg": "没有要更新的字段"}), 400
        
        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                updates = []
                params = []
                
                if 'username' in data:
                    updates.append("username = %s")
                    params.append(data['username'])
                
                if 'roleid' in data:
                    updates.append("roleid = %s")
                    params.append(data['roleid'])
                
                if 'rolename' in data:
                    updates.append("rolename = %s")
                    params.append(data['rolename'])
                
                if 'mark' in data:
                    updates.append("mark = %s")
                    params.append(data['mark'])
                
                if not updates:
                    return jsonify({"code": 400, "msg": "没有要更新的字段"}), 400
                
                params.append(user_id)
                sql = f"UPDATE user_admin SET {', '.join(updates)} WHERE userid = %s"
                cursor.execute(sql, params)
                conn.commit()
                
                if cursor.rowcount > 0:
                    return jsonify({"code": 200, "msg": "更新成功"})
                else:
                    return jsonify({"code": 404, "msg": "用户不存在"}), 404
        except Exception as e:
            conn.rollback()
            return jsonify({"code": 500, "msg": f"更新失败: {str(e)}"}), 500
        finally:
            conn.close()
    except Exception as e:
        return jsonify({"code": 500, "msg": f"更新失败: {str(e)}"}), 500


@user_bp.route('/user/delete', methods=['POST'])
def delete_user():
    """
    删除用户（删）
    请求参数: {"userid": 1}
    """
    try:
        data = request.get_json()
        
        if not data or 'userid' not in data:
            return jsonify({"code": 400, "msg": "请传入用户ID"}), 400
        
        user_id = data.get('userid')
        
        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("DELETE FROM user_admin WHERE userid = %s", (user_id,))
                conn.commit()
                
                if cursor.rowcount > 0:
                    return jsonify({"code": 200, "msg": "删除成功"})
                else:
                    return jsonify({"code": 404, "msg": "用户不存在"}), 404
        except Exception as e:
            conn.rollback()
            return jsonify({"code": 500, "msg": f"删除失败: {str(e)}"}), 500
        finally:
            conn.close()
    except Exception as e:
        return jsonify({"code": 500, "msg": f"删除失败: {str(e)}"}), 500
