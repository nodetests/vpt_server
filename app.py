# -*- coding: utf-8 -*-
"""
Flask服务端主入口 - 整合所有模块
"""

from flask import Flask, jsonify
from flask_cors import CORS
from config import SECRET_KEY, DEBUG

# 导入各个模块的蓝图
from app.auth import auth_bp
from app.menu import menu_bp
from app.account import account_bp
from app.user import user_bp
from app.adver import adver_bp
from app.mark.trend import mark_trend_bp


def create_app():
    """
    创建Flask应用实例
    """
    app = Flask(__name__)
    app.secret_key = SECRET_KEY
    app.config['DEBUG'] = DEBUG
    
    # 解决跨域问题 - 允许所有来源的请求
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    
    # 注册蓝图
    app.register_blueprint(auth_bp, url_prefix='/api')
    app.register_blueprint(menu_bp, url_prefix='/api')
    app.register_blueprint(account_bp, url_prefix='/api')
    app.register_blueprint(user_bp, url_prefix='/api')
    app.register_blueprint(adver_bp, url_prefix='/api')
    app.register_blueprint(mark_trend_bp, url_prefix='/api')
    @app.route('/')
    def index():
        return jsonify({
            "code": 200,
            "msg": "欢迎使用Flask服务端API",
            "modules": {
                "auth": "登录认证模块",
                "menu": "菜单管理模块", 
                "account": "账号管理模块",
                "user": "用户管理模块",
                "adver": "广告素材分析模块",
                "mark_trend": "市场趋势模块"
            }
        })
    
    return app


app = create_app()


if __name__ == '__main__':
    print("服务已启动，访问 http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
