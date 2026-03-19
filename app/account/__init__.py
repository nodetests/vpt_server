# -*- coding: utf-8 -*-
"""
账号管理模块 - 处理账号的增删改查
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
account_bp = Blueprint('account', __name__)


@account_bp.route('/account/list', methods=['GET'])
def get_accounts():
    """
    获取所有账号列表（查询）
    """
    try:
        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT id, name, platformId, platformName FROM accout_admin ORDER BY id")
                accounts = cursor.fetchall()
                return jsonify({"code": 200, "msg": "success", "data": accounts})
        finally:
            conn.close()
    except Exception as e:
        return jsonify({"code": 500, "msg": f"获取账号失败: {str(e)}"}), 500


@account_bp.route('/account/add', methods=['POST'])
def add_account():
    """
    添加账号（增）
    请求参数: {"name": "xxx", "platformId": "xxx", "platformName": "xxx"}
    """
    try:
        data = request.get_json()
        
        if not data or 'name' not in data or 'platformId' not in data:
            return jsonify({"code": 400, "msg": "请输入账号名称和平台ID"}), 400
        
        name = data.get('name')
        platformId = data.get('platformId')
        platformName = data.get('platformName', '')
        
        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO accout_admin (name, platformId, platformName) VALUES (%s, %s, %s)",
                    (name, platformId, platformName)
                )
                conn.commit()
                return jsonify({"code": 200, "msg": "添加成功", "data": {"id": cursor.lastrowid}})
        except Exception as e:
            conn.rollback()
            return jsonify({"code": 500, "msg": f"添加失败: {str(e)}"}), 500
        finally:
            conn.close()
    except Exception as e:
        return jsonify({"code": 500, "msg": f"添加失败: {str(e)}"}), 500


@account_bp.route('/account/update', methods=['POST'])
def update_account():
    """
    更新账号（改）
    请求参数: {"id": 1, "name": "xxx", "platformId": "xxx", "platformName": "xxx"}
    """
    try:
        data = request.get_json()
        
        if not data or 'id' not in data:
            return jsonify({"code": 400, "msg": "请传入账号ID"}), 400
        
        account_id = data.pop('id')
        
        if not data:
            return jsonify({"code": 400, "msg": "没有要更新的字段"}), 400
        
        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                updates = []
                params = []
                
                if 'name' in data:
                    updates.append("name = %s")
                    params.append(data['name'])
                
                if 'platformId' in data:
                    updates.append("platformId = %s")
                    params.append(data['platformId'])
                
                if 'platformName' in data:
                    updates.append("platformName = %s")
                    params.append(data['platformName'])
                
                if not updates:
                    return jsonify({"code": 400, "msg": "没有要更新的字段"}), 400
                
                params.append(account_id)
                sql = f"UPDATE accout_admin SET {', '.join(updates)} WHERE id = %s"
                cursor.execute(sql, params)
                conn.commit()
                
                if cursor.rowcount > 0:
                    return jsonify({"code": 200, "msg": "更新成功"})
                else:
                    return jsonify({"code": 404, "msg": "账号不存在"}), 404
        except Exception as e:
            conn.rollback()
            return jsonify({"code": 500, "msg": f"更新失败: {str(e)}"}), 500
        finally:
            conn.close()
    except Exception as e:
        return jsonify({"code": 500, "msg": f"更新失败: {str(e)}"}), 500


@account_bp.route('/account/delete', methods=['POST'])
def delete_account():
    """
    删除账号（删）
    请求参数: {"id": 1}
    """
    try:
        data = request.get_json()
        
        if not data or 'id' not in data:
            return jsonify({"code": 400, "msg": "请传入账号ID"}), 400
        
        account_id = data.get('id')
        
        conn = get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("DELETE FROM accout_admin WHERE id = %s", (account_id,))
                conn.commit()
                
                if cursor.rowcount > 0:
                    return jsonify({"code": 200, "msg": "删除成功"})
                else:
                    return jsonify({"code": 404, "msg": "账号不存在"}), 404
        except Exception as e:
            conn.rollback()
            return jsonify({"code": 500, "msg": f"删除失败: {str(e)}"}), 500
        finally:
            conn.close()
    except Exception as e:
        return jsonify({"code": 500, "msg": f"删除失败: {str(e)}"}), 500
