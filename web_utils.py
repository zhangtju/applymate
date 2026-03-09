from typing import Optional, Dict, Any

import requests
from bs4 import BeautifulSoup

from llm_client import call_llm


def fetch_page_text(url: str, timeout: int = 10) -> str:
    """
    简单抓取网页正文文本，用于教授 / 岗位信息提取。
    仅做轻量解析，复杂网站可能不完全准确。
    """
    if not url:
        return ""

    try:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/122.0 Safari/537.36"
            )
        }
        resp = requests.get(url, headers=headers, timeout=timeout)
        resp.raise_for_status()

        # 重要：自动根据网页声明/探测设定正确编码，避免中文站点乱码
        # 某些站点会默认成 ISO-8859-1，这里用 apparent_encoding 修正
        if not resp.encoding or resp.encoding.lower() in ("iso-8859-1", "latin-1"):
            try:
                resp.encoding = resp.apparent_encoding or resp.encoding
            except Exception:
                # fallback: 保留原 encoding
                pass

        html = resp.text
    except Exception:
        return ""

    try:
        soup = BeautifulSoup(html, "html.parser")
        # 去掉脚本 / 样式等无关内容
        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()

        text = soup.get_text(separator="\n")
        # 简单清洗空白字符
        cleaned = "\n".join(
            line.strip() for line in text.splitlines() if line.strip()
        )
        # 限制长度，避免 prompt 过长
        return cleaned[:8000]
    except Exception:
        return ""


PROFESSOR_SITE_SUMMARY_SYSTEM_PROMPT = """
You are an expert academic profile analysis assistant.
Your job is to read a professor's profile webpage text and extract a concise research summary.

The user will later write outreach emails to this professor, so focus on: research areas, main topics, typical methods, and 2–3 representative publications or projects.

IMPORTANT:
- DO NOT include contact information (email, phone, address) in the summary.
- Ignore navigation menus, footer information, and generic university text as much as possible.

Return ONLY valid JSON in this exact format:
{
  "name": "<professor full name, if identifiable>",
  "research_info": "A concise paragraph summarizing the professor's research areas, typical topics, methods, and key contributions, in the requested language."
}

Do NOT wrap the JSON in markdown backticks. Do NOT add any commentary outside the JSON.
"""


def summarize_professor_research_from_site(
    page_text: str,
    preferred_language: str = "Chinese",
) -> Dict[str, Any]:
    """
    调用 LLM 从教授主页文本中提炼出名字（如果能识别）和一段研究方向简介，
    用于自动预填 Professor Research / Lab Info。
    """
    if not page_text.strip():
        return {}

    # 控制长度，避免 prompt 过长
    snippet = page_text[:6000]

    user_prompt = f"""
Preferred Language: {preferred_language}

Here is the raw text extracted from a professor's profile webpage:

{snippet}

Please extract the JSON as requested.
"""

    result = call_llm(
        PROFESSOR_SITE_SUMMARY_SYSTEM_PROMPT,
        user_prompt,
        temperature=0.3,
        max_tokens=600,
    )

    if isinstance(result, dict):
        return result
    return {}

