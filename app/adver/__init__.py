# -*- coding: utf-8 -*-
"""
广告素材分析模块 - 使用火山引擎豆包大模型分析竞品素材和广告词
"""

# 加载环境变量 - 从.env文件读取配置
from dotenv import load_dotenv

# 系统路径操作
import os
import json

# Flask框架 - 用于创建Web应用和API
from flask import Blueprint, request, jsonify

# 加载.env文件中的环境变量
load_dotenv()

# 火山引擎方舟SDK - 用于调用豆包大模型
from volcenginesdkarkruntime import Ark

# 创建蓝图 - 用于模块化路由
adver_bp = Blueprint('adver_bp', __name__)

# 初始化火山引擎客户端
API_KEY = os.getenv("DOUBAO_API_KEY")
BASE_URL = os.getenv("DOUBAO_BASE_URL")
DEPLOY_ID = os.getenv("VOLC_DEPLOY_ID", "doubao-seed-2-0-code-preview-260215")

# 创建Ark客户端实例
client = Ark(
    api_key=API_KEY,
    base_url=BASE_URL
)


@adver_bp.route('/adver/analyze', methods=['POST'])
def analyze_product():
    """
    分析竞品素材和广告词
    请求参数: {
        "productName": "产品名称",
        "biddingType": "竞价方式",    // 如: "OCPM", "CPC", "CPA"等
        "pricingType": "出价方式",    // 字符串类型，如: "手动出价", "自动出价"等
        "analyzeDays": 3,            // 分析天数，默认3天
        "returnNum": 10              // 返回条数，默认10条
    }
    返回: {
        "materialName": "xxx",
        "videoUrl": "xxx",
        "landingPageUrl": "xxx",
        "biddingType": "xxx",
        "pricingType": "xxx",
        "optimizationSuggestions": {
            "general": "通用优化建议",
            "juGuangTong": "巨量优化步骤",
            "guangDianTong": "广点通优化步骤"
        }
    }
    """
    try:
        data = request.get_json()
        
        # 参数校验
        if not data or 'productName' not in data:
            return jsonify({"code": 400, "msg": "请输入产品名称"}), 400
        
        product_name = data.get('productName')
        bidding_type = data.get('biddingType', 'OCPM')
        pricing_type = data.get('pricingType', '')
        analyze_days = data.get('analyzeDays', 3)
        return_num = data.get('returnNum', 10)
        
        # 构建提示词
        pricing_info = f"竞价方式为'{bidding_type}'，出价方式为'{pricing_type}'" if pricing_type else f"竞价方式为'{bidding_type}'"
        
        prompt = f"""你是一位资深的广告优化师，请为"{product_name}"这类产品生成广告素材优化方案。

背景说明：
- 由于涉及商业隐私，无法获取实时的竞品投放数据
- 请基于行业通用经验和"{product_name}"的产品特点，生成模拟的优质素材示例和优化建议
- 竞价方式：{bidding_type}，出价方式：{pricing_type if pricing_type else '手动出价'}

要求：
1. 返回至少{return_num}条模拟的优质素材示例，每条包含以下字段（JSON数组格式）：
   - materialName: 素材名称（示例名称，如"产品卖点展示"、"用户痛点解决"等）
   - videoUrl: 视频URL（使用示例URL，如"https://example.com/sample_video.mp4"）
   - landingPageUrl: 落地页URL（使用示例URL，如"https://example.com/landing.html"）
   - biddingType: 竞价方式（使用请求中的：{bidding_type}）
   - pricingType: 出价方式（使用请求中的：{pricing_type if pricing_type else '手动出价'}）
   - optimizationSuggestions: 优化建议对象，包含以下字段：
     * general: 通用优化建议（基于产品特点的优化方向）
     * juGuangTong: 巨量平台优化简略步骤
     * guangDianTong: 广点通平台优化简略步骤

2. 优化建议要专业且可执行，包括：
   - 素材内容优化方向（如：开头3秒吸引力、产品卖点展示方式、结尾引导话术等）
   - 目标受众定向建议
   - 投放时段建议
   - A/B测试建议
   - 巨量平台具体操作步骤
   - 广点通平台具体操作步骤

3. 返回格式必须是有效的数组，尽量多返回数据，请直接返回数组，不要其他文字说明。"""

        # 调用豆包API，增加max_tokens以支持更长响应
        answer = call_doubao_api(prompt)
        
        # 尝试解析JSON
        result_data = parse_json_response(answer)
        
        return jsonify({
            "code": 200,
            "msg": "分析成功",
            "data": {
                "productName": product_name,
                "biddingType": bidding_type,
                "pricingType": pricing_type,
                "analyzeDays": analyze_days,
                "returnNum": return_num,
                "result": result_data
            }
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"code": 500, "msg": f"分析失败: {str(e)}"}), 500


@adver_bp.route('/adver/generate', methods=['POST'])
def generate_ad():
    """
    生成广告文案
    请求参数: {"prompt": "广告描述"}
    """
    try:
        data = request.get_json()
        
        if not data or 'prompt' not in data:
            return jsonify({"code": 400, "msg": "请输入广告描述"}), 400
        
        prompt = data.get('prompt')
        
        # 调用豆包API
        answer = call_doubao_api(prompt)
        
        return jsonify({
            "code": 200,
            "msg": "广告生成成功",
            "data": {
                "prompt": prompt,
                "answer": answer
            }
        })
    except Exception as e:
        return jsonify({"code": 500, "msg": f"广告生成失败: {str(e)}"}), 500


def call_doubao_api(prompt):
    """
    调用火山引擎豆包API
    
    参数:
        prompt: 给大模型的提示词
    
    返回:
        大模型的回复内容
    """
    try:
        response = client.chat.completions.create(
            model=DEPLOY_ID,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=20000  # 增加token限制以支持更长响应
        )
        
        answer = response.choices[0].message.content
        return answer
        
    except Exception as e:
        return f"请求豆包API出错: {str(e)}"


def parse_json_response(answer):
    """
    解析大模型返回的JSON响应
    
    参数:
        answer: 大模型返回的原始文本
    
    返回:
        解析后的JSON数据（列表或原始文本）
    """
    # 尝试提取JSON部分
    json_str = None
    
    # 方法1: 查找 ```json ... ``` 块
    if '```json' in answer:
        json_str = answer.split('```json')[1].split('```')[0].strip()
    # 方法2: 查找 ``` ... ``` 块
    elif '```' in answer:
        parts = answer.split('```')
        for part in parts[1:]:
            if part.strip():
                json_str = part.strip()
                break
    
    # 方法3: 尝试直接解析整个响应
    if json_str is None:
        json_str = answer.strip()
    
    # 尝试解析JSON
    try:
        return json.loads(json_str)
    except json.JSONDecodeError:
        pass
    
    # 方法4: 尝试提取数组部分
    try:
        # 查找第一个 [ 和最后一个 ]
        start = answer.find('[')
        end = answer.rfind(']')
        if start != -1 and end != -1 and end > start:
            json_str = answer[start:end+1]
            return json.loads(json_str)
    except:
        pass
    
    # 如果都无法解析，返回原始文本
    return answer


class VolcLLM:
    """
    封装火山引擎LLM，用于生成广告优化策略
    """
    def __init__(self):
        self.client = Ark(
            api_key=os.getenv("DOUBAO_API_KEY"),
            base_url=os.getenv("DOUBAO_BASE_URL")
        )
        self.deploy_id = os.getenv("VOLC_DEPLOY_ID", "doubao-seed-2-0-code-preview-260215")
        self.temperature = 0.3

    def generate_strategy(self, prompt: str) -> str:
        try:
            resp = self.client.chat.completions.create(
                model=self.deploy_id,
                messages=[{"role": "user", "content": prompt}],
                temperature=self.temperature,
                max_tokens=8000
            )
            return resp.choices[0].message.content if resp.choices else "暂无策略"
        except Exception as e:
            return f"生成策略失败：{str(e)}"
