import os
from dotenv import load_dotenv
from openai import OpenAI

# 读取 .env
load_dotenv()

API_KEY = os.getenv("OPENAI_API_KEY")
BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.deepseek.com")
MODEL_NAME = os.getenv("MODEL_NAME", "deepseek-chat")

if not API_KEY:
    raise ValueError("OPENAI_API_KEY 未在 .env 中配置，请检查 .env 文件。")

client = OpenAI(
    api_key=API_KEY,
    base_url=BASE_URL
)


def call_llm(system_prompt: str, user_prompt: str, temperature: float = 0.7, max_tokens: int = 800) -> str:
    """
    调用大模型，返回生成文本
    """
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=temperature,
            max_tokens=max_tokens
        )

        content = response.choices[0].message.content
        return content.strip() if content else "模型返回为空。"

    except Exception as e:
        return f"调用模型失败：{str(e)}"