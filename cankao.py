import os
import time
import json
import pandas as pd
import schedule
import requests
from datetime import datetime
from dotenv import load_dotenv
from volcengine.maas.v2 import MaasService, MaasException
import smtplib
from email.mime.text import MIMEText
from email.header import Header

# 加载环境变量（火山API、邮件、微信配置）
load_dotenv()

# ---------------------- 1. 火山LLM初始化（多账户策略生成核心） ----------------------
class VolcLLM:
    """封装火山引擎LLM，生成多账户广告优化策略"""
    def __init__(self):
        self.maas = MaasService()
        self.maas.set_ak(os.getenv("VOLC_ACCESS_KEY"))
        self.maas.set_sk(os.getenv("VOLC_SECRET_KEY"))
        self.deploy_id = os.getenv("VOLC_DEPLOY_ID")
        self.temperature = 0.3  # 策略生成更稳定

    def generate_multi_account_strategy(self, multi_account_data: dict, competitor_data: list) -> str:
        """
        生成多账户广告优化策略
        :param multi_account_data: 多账户广告数据（key=账户名，value=账户数据）
        :param competitor_data: 竞品广告数据列表
        :return: 分账户优化策略文本
        """
        try:
            prompt = f"""
            你是巨量广告多账户优化专家，根据以下信息生成精准的分账户投放优化策略：
            一、多账户广告数据：
            {json.dumps(multi_account_data, ensure_ascii=False, indent=2)}
            二、竞品优质素材数据：
            {json.dumps(competitor_data, ensure_ascii=False, indent=2)}
            三、优化要求：
            1. 针对每个账户的成本、转化数据给出差异化优化建议；
            2. 结合竞品优质素材（广告词/视频）给出各账户素材调整方向；
            3. 策略需具体可落地（如出价调整幅度、素材替换建议、投放时段优化）；
            4. 优先标注成本预警账户的紧急优化措施；
            5. 语言简洁，分账户分点说明。
            """
            req = {
                "model": {"name": self.deploy_id},
                "messages": [{"role": "user", "content": prompt}],
                "parameters": {"temperature": self.temperature, "max_new_tokens": 3000}
            }
            resp = self.maas.chat(req)
            return resp["choices"][0]["message"]["content"] if resp and resp.get("choices") else "暂无优化策略"
        except Exception as e:
            return f"生成多账户策略失败：{str(e)}"

# ---------------------- 2. Excel竞品数据管理模块 ----------------------
class CompetitorExcelManager:
    """Excel管理：定时存储多账户竞品的广告词、视频地址，支持去重"""
    def __init__(self, file_path: str = "multi_account_competitor_ads.xlsx"):
        self.file_path = file_path
        # 初始化Excel表（含账户维度）
        if not os.path.exists(file_path):
            df = pd.DataFrame(columns=[
                "监控账户", "竞品名称", "广告词", "视频地址", 
                "采集时间", "效果评级", "素材类型"
            ])
            df.to_excel(file_path, index=False)

    def add_competitor_data(self, monitor_account: str, competitor_name: str, 
                           ad_text: str, video_url: str, rating: str = "未知", material_type: str = "视频"):
        """添加竞品数据，自动去重（避免重复采集）"""
        # 读取现有数据
        df = pd.read_excel(self.file_path)
        # 去重判断：同一账户+同一竞品+同一广告词视为重复
        duplicate = df[
            (df["监控账户"] == monitor_account) &
            (df["竞品名称"] == competitor_name) &
            (df["广告词"] == ad_text)
        ]
        if not duplicate.empty:
            print(f"⚠️ 重复数据，跳过添加：{monitor_account} - {competitor_name} - {ad_text[:20]}...")
            return
        
        # 添加新数据
        new_data = {
            "监控账户": monitor_account,
            "竞品名称": competitor_name,
            "广告词": ad_text,
            "视频地址": video_url,
            "采集时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "效果评级": rating,
            "素材类型": material_type
        }
        df = pd.concat([df, pd.DataFrame([new_data])], ignore_index=True)
        df.to_excel(self.file_path, index=False)
        print(f"✅ 竞品数据已添加：{monitor_account} - {competitor_name} - {ad_text[:20]}...")

    def get_competitor_data_by_account(self, account_name: str) -> list:
        """按账户读取竞品数据"""
        df = pd.read_excel(self.file_path)
        account_data = df[df["监控账户"] == account_name]
        return account_data.to_dict("records")

    def get_all_competitor_data(self) -> list:
        """读取所有账户的竞品数据"""
        df = pd.read_excel(self.file_path)
        return df.to_dict("records")

# ---------------------- 3. 多账户成本预警模块（邮件+微信提醒） ----------------------
class MultiAccountCostAlert:
    """多账户成本预警：支持邮件+企业微信（微信生态）提醒"""
    def __init__(self, account_thresholds: dict):
        """
        :param account_thresholds: 各账户成本阈值，如 {"账户A": 5000, "账户B": 8000}
        """
        self.account_thresholds = account_thresholds
        # 邮件配置（从.env读取）
        self.email_config = {
            "sender": os.getenv("ALERT_EMAIL_SENDER"),
            "password": os.getenv("ALERT_EMAIL_PASSWORD"),
            "receiver": os.getenv("ALERT_EMAIL_RECEIVER"),
            "smtp_server": os.getenv("ALERT_SMTP_SERVER", "smtp.163.com"),
            "smtp_port": int(os.getenv("ALERT_SMTP_PORT", 465))
        }
        # 企业微信机器人配置（从.env读取）
        self.wechat_webhook = os.getenv("WECHAT_WEBHOOK_URL")

    def send_email_alert(self, alert_msg: str):
        """发送邮件提醒"""
        try:
            msg = MIMEText(alert_msg, "plain", "utf-8")
            msg["From"] = Header(self.email_config["sender"], "utf-8")
            msg["To"] = Header(self.email_config["receiver"], "utf-8")
            msg["Subject"] = Header("巨量广告多账户成本预警", "utf-8")

            # 发送邮件
            smtp = smtplib.SMTP_SSL(self.email_config["smtp_server"], self.email_config["smtp_port"])
            smtp.login(self.email_config["sender"], self.email_config["password"])
            smtp.sendmail(self.email_config["sender"], self.email_config["receiver"], msg.as_string())
            smtp.quit()
            print("📧 成本预警邮件已发送！")
        except Exception as e:
            print(f"❌ 邮件发送失败：{str(e)}")

    def send_wechat_alert(self, alert_msg: str):
        """发送企业微信（微信）提醒"""
        if not self.wechat_webhook:
            print("❌ 企业微信webhook未配置，跳过微信提醒")
            return
        try:
            data = {
                "msgtype": "text",
                "text": {
                    "content": alert_msg,
                    "mentioned_list": ["@all"]  # 可选：@所有人
                }
            }
            resp = requests.post(self.wechat_webhook, json=data, timeout=10)
            if resp.json().get("errcode") == 0:
                print("📱 成本预警微信提醒已发送！")
            else:
                print(f"❌ 微信提醒发送失败：{resp.text}")
        except Exception as e:
            print(f"❌ 微信提醒发送失败：{str(e)}")

    def check_multi_account_cost(self, account_costs: dict) -> list:
        """
        检查多账户成本，触发预警
        :param account_costs: 各账户当前成本，如 {"账户A": 5200, "账户B": 7800}
        :return: 预警账户列表
        """
        alert_accounts = []
        for account, current_cost in account_costs.items():
            threshold = self.account_thresholds.get(account, 0)
            if current_cost >= threshold:
                alert_msg = f"""
⚠️ 巨量广告成本预警 ⚠️
监控时间：{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
预警账户：{account}
当前成本：{current_cost} 元
预警阈值：{threshold} 元
成本超出幅度：{round((current_cost - threshold)/threshold*100, 2)}%
"""
                # 触发多渠道提醒
                self.send_email_alert(alert_msg)
                self.send_wechat_alert(alert_msg)
                alert_accounts.append(account)
                print(alert_msg)
        return alert_accounts

# ---------------------- 4. 竞品素材自动采集模块 ----------------------
class CompetitorCollector:
    """竞品素材自动采集（模拟对接第三方工具/巨量API）"""
    def __init__(self, excel_manager: CompetitorExcelManager):
        self.excel_manager = excel_manager

    def collect_competitor_data(self, monitor_accounts: list):
        """
        采集指定账户的竞品素材（实际需对接蝉妈妈/飞瓜/巨量创意API）
        :param monitor_accounts: 需监控的账户列表，如 ["账户A", "账户B"]
        """
        print(f"\n🔍 开始采集竞品素材（{datetime.now()}）...")
        # 模拟竞品数据（实际需替换为真实API调用）
        mock_competitor_data = {
            "账户A": [
                {"name": "竞品A", "ad_text": "爆款新品！限时立减80元，仅限今日", "video_url": "https://example.com/a1.mp4", "rating": "优质"},
                {"name": "竞品B", "ad_text": "全网热销20万+，错过再等一年！", "video_url": "https://example.com/a2.mp4", "rating": "一般"}
            ],
            "账户B": [
                {"name": "竞品C", "ad_text": "新品首发，买一送一，点击立即抢购", "video_url": "https://example.com/b1.mp4", "rating": "优质"},
                {"name": "竞品D", "ad_text": "性价比之王，闭眼入不亏！", "video_url": "https://example.com/b2.mp4", "rating": "良好"}
            ]
        }

        # 写入Excel
        for account in monitor_accounts:
            competitors = mock_competitor_data.get(account, [])
            for comp in competitors:
                self.excel_manager.add_competitor_data(
                    monitor_account=account,
                    competitor_name=comp["name"],
                    ad_text=comp["ad_text"],
                    video_url=comp["video_url"],
                    rating=comp["rating"]
                )
        print(f"✅ 竞品素材采集完成！\n")

# ---------------------- 5. 核心多账户Agent整合 ----------------------
class JuLiangMultiAccountAgent:
    """巨量广告多账户优化Agent：定时采集竞品+多账户成本预警+策略生成"""
    def __init__(self, account_thresholds: dict):
        self.llm = VolcLLM()
        self.excel_manager = CompetitorExcelManager()
        self.cost_alert = MultiAccountCostAlert(account_thresholds)
        self.competitor_collector = CompetitorCollector(self.excel_manager)
        self.monitor_accounts = list(account_thresholds.keys())  # 需监控的账户列表

    def run_scheduled_tasks(self):
        """启动定时任务：每半小时采集竞品+检查成本"""
        print(f"🚀 巨量广告多账户Agent已启动！")
        print(f"监控账户：{self.monitor_accounts}")
        print(f"定时任务：每30分钟采集竞品素材+检查成本\n")

        # 任务1：每30分钟采集竞品素材
        schedule.every(30).minutes.do(
            lambda: self.competitor_collector.collect_competitor_data(self.monitor_accounts)
        )

        # 任务2：每30分钟检查多账户成本（需对接真实成本接口）
        schedule.every(30).minutes.do(
            lambda: self.cost_alert.check_multi_account_cost(self.get_real_multi_account_cost())
        )

        # 立即执行一次初始任务
        self.competitor_collector.collect_competitor_data(self.monitor_accounts)
        self.cost_alert.check_multi_account_cost(self.get_real_multi_account_cost())

        # 持续运行
        while True:
            schedule.run_pending()
            time.sleep(60)

    def get_real_multi_account_cost(self) -> dict:
        """
        获取多账户真实成本（需对接巨量广告API）
        此处为模拟数据，实际需替换为API调用
        """
        # 模拟各账户当前成本
        mock_costs = {
            "账户A": 5200,  # 超过阈值5000
            "账户B": 7800   # 未超过阈值8000
        }
        return mock_costs

    def generate_multi_account_strategy(self) -> str:
        """生成多账户优化策略"""
        # 获取多账户成本数据
        account_costs = self.get_real_multi_account_cost()
        # 构造多账户完整数据
        multi_account_data = {}
        for account in self.monitor_accounts:
            multi_account_data[account] = {
                "当前成本": account_costs[account],
                "预警阈值": self.cost_alert.account_thresholds[account],
                "成本状态": "预警" if account_costs[account] >= self.cost_alert.account_thresholds[account] else "正常",
                "投放时段": "09:00-23:00"  # 模拟投放时段
            }
        # 获取所有竞品数据
        competitor_data = self.excel_manager.get_all_competitor_data()
        # 生成策略
        return self.llm.generate_multi_account_strategy(multi_account_data, competitor_data)

# ---------------------- 6. 运行Agent ----------------------
if __name__ == "__main__":
    # 配置多账户成本阈值：key=账户名，value=预警阈值（元）
    ACCOUNT_THRESHOLDS = {
        "账户A": 5000,
        "账户B": 8000
    }

    # 初始化Agent
    multi_agent = JuLiangMultiAccountAgent(ACCOUNT_THRESHOLDS)

    # 可选：生成多账户优化策略（手动触发）
    print("📋 多账户广告优化策略：")
    strategy = multi_agent.generate_multi_account_strategy()
    print(strategy)
    print("\n" + "-"*50 + "\n")

    # 启动定时任务（采集竞品+成本预警）
    # 注：实际运行时，注释掉上面的策略生成，只保留这一行
    # multi_agent.run_scheduled_tasks()