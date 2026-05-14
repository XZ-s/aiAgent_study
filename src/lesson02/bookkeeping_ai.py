import json
import os

from openai import OpenAI
from dotenv import load_dotenv
from pydantic import BaseModel,Field

# =====================
# 第一步：定义字段类型和描述
class AccountItem(BaseModel):
    amount:str = Field(description="交易金额，必须是数字。如果未提及金额，默认为 0.0")
    category: str = Field(description="交易分类，只能从以下选择：[餐饮, 交通, 购物, 娱乐, 居家, 医疗, 学习, 其他]")
    product: str = Field(description="具体的商品或服务名称")
    sentiment: str = Field(description="消费时的情绪，例如：开心, 后悔, 心疼, 期待, 平淡 等等，可以自行总结")
    # 🔥 新增字段：AI 的情感反馈
    ai_comment: str = Field(
        description="根据用户的消费内容和情绪，给出一句简短的反馈。如果是乱花钱可以幽默吐槽，如果是必要消费给予肯定，如果是心情不好则给予安慰。")

# 把Pydantic类转换成AI能读懂的JSON Schema描述
# ensure_ascii = False 是为了让中文正常显示，不变成\uxxxx
schema_str = json.dumps(AccountItem.model_json_schema(),ensure_ascii=False,indent=2)

# 第二步，创建System Prompt
system_prompt = f"""
    你是一个不仅会记账，还很懂心理学的贴心助手。
    请分析用户的输入，提取关键信息，并给出情感反馈。

    【重要规则】
    1. 根据常识自动推断分类。
    2. 严格按照以下 JSON Schema 格式输出 JSON 数据，禁止包含 markdown：
    {schema_str}
    """

# 第三步 创建client和会话
# 加载环境变量
load_dotenv()
# 创建client
client = OpenAI(
    api_key=os.getenv("DEEP_SEEK_API_KEY"),
    base_url = os.getenv("DEEP_SEEK_API_URL")
)
user_input = input("\n📝 请输入账单描述: ").strip()
# 调用大模式
response = client.chat.completions.create(
    model="deepseek-chat",
    messages=[
        {"role":'system',"content":system_prompt},
        {"role":'user',"content":user_input}
    ],
    # 【关键】强制模型进入 JSON 模式，防止它胡乱说话
    response_format={"type": "json_object"}
)

# 4. 获取结果字符串
json_str = response.choices[0].message.content

# 5. 【验证】将 JSON 字符串倒回 Pydantic 对象
data = json.loads(json_str) #json.loads()是 Python 中用于将 JSON 字符串解析为 Python 对象的方法。
result = AccountItem(**data)

print("data",data)
print("result",result)