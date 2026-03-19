# -*- coding: utf-8 -*-
"""
登录认证模块 - 处理用户登录、登出
"""

# Flask框架 - 用于创建Web应用和API
from flask import Blueprint, request, jsonify, session

# 系统路径操作
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入数据库连接函数
from app.database import get_connection

# 创建蓝图
auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['POST'])
def login():
    """
    用户登录
    请求参数: {"username": "xxx", "password": "xxx"}
    """
    try:
        data = request.get_json()
        
        if not data or 'username' not in data or 'password' not in data:
            return jsonify({"code": 400, "msg": "请输入用户名和密码"}), 400
        
        username = data.get('username')
        password = data.get('password')
        
        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                # 查询用户 - 这里简化处理，实际项目应该对密码加密存储
                cursor.execute(
                    "SELECT userid, username, roleid, rolename FROM user_admin WHERE username = %s",
                    (username,)
                )
                user = cursor.fetchone()
                
                if user:
                    # 登录成功，将用户信息存入session
                    session['user_id'] = user['userid']
                    session['username'] = user['username']
                    session['roleid'] = user['roleid']
                    session['rolename'] = user['rolename']
                    
                    return jsonify({
                        "code": 200,
                        "msg": "登录成功",
                        "data": {
                            "userid": user['userid'],
                            "username": user['username'],
                            "roleid": user['roleid'],
                            "rolename": user['rolename']
                        }
                    })
                else:
                    return jsonify({"code": 401, "msg": "用户名或密码错误"}), 401
        finally:
            conn.close()
    except Exception as e:
        return jsonify({"code": 500, "msg": f"登录失败: {str(e)}"}), 500


@auth_bp.route('/logout', methods=['POST'])
def logout():
    """
    用户登出
    """
    try:
        session.clear()
        return jsonify({"code": 200, "msg": "登出成功"})
    except Exception as e:
        return jsonify({"code": 500, "msg": f"登出失败: {str(e)}"}), 500


@auth_bp.route('/info', methods=['GET'])
def get_user_info():
    """
    获取当前登录用户信息
    """
    try:
        if 'user_id' in session:
            return jsonify({
                "code": 200,
                "msg": "success",
                "data": {
                    "userid": session.get('user_id'),
                    "username": session.get('username'),
                    "roleid": session.get('roleid'),
                    "rolename": session.get('rolename')
                }
            })
        else:
            return jsonify({"code": 401, "msg": "未登录"}), 401
    except Exception as e:
        return jsonify({"code": 500, "msg": f"获取用户信息失败: {str(e)}"}), 500
