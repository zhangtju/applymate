from typing import Any, Dict, Optional

from pypdf import PdfReader

from llm_client import call_llm


def extract_text_from_pdf(file) -> str:
    """
    接收一个 Streamlit 上传的 PDF 文件对象或本地文件路径，返回提取出的纯文本。
    简单逐页拼接，足够支持当前 LLM 分析使用。
    """
    if file is None:
        return ""

    try:
        # Streamlit 上传的是一个类似 BytesIO 的对象，直接丢给 PdfReader 即可
        reader = PdfReader(file)
        texts = []
        for page in reader.pages:
            try:
                page_text: Optional[str] = page.extract_text()
                if page_text:
                    texts.append(page_text)
            except Exception:
                # 某一页解析失败可以忽略，继续其他页面
                continue

        return "\n\n".join(texts).strip()
    except Exception:
        # 出现问题时返回空字符串，交给上层做兜底处理
        return ""


RESUME_PARSE_SYSTEM_PROMPT = """
You are an expert resume parsing assistant.
Your job is to read a raw resume text (possibly messy) and extract a clean, structured summary.

The user is mainly applying for research / professor outreach and internships.

Please parse the resume into the following fields, using EITHER English or Chinese depending on the original resume language.

IMPORTANT PRIVACY INSTRUCTIONS:
- Ignore and DO NOT include any personal contact information in any field, especially in the summary.
- This includes: phone numbers, email addresses, home addresses, ID numbers, dates of birth, and any similar personal identifiers.

SUMMARY STYLE:
- The "summary" field should be 3–6 concise sentences describing the applicant's academic background, research interests, projects, internships, and strengths.
- It should read like a short narrative background introduction, NOT like a raw bullet-point list or a copy-paste of the whole resume.
- Do not include contact information or overly detailed personal data in the summary.

Return ONLY valid JSON in this exact format:
{
  "education": [
    {
      "school": "...",
      "degree": "...",
      "major": "...",
      "start_end": "...",
      "highlights": ["...", "..."]
    }
  ],
  "projects": [
    {
      "name": "...",
      "role": "...",
      "time": "...",
      "description": "...",
      "highlights": ["...", "..."]
    }
  ],
  "experience": [
    {
      "company": "...",
      "position": "...",
      "time": "...",
      "description": "...",
      "highlights": ["...", "..."]
    }
  ],
  "skills": ["...", "..."],
  "publications": [
    {
      "title": "...",
      "venue": "...",
      "year": "...",
      "authors": "..."
    }
  ],
  "research_areas": ["...", "..."],
  "summary": "..."
}

If some sections do not exist in the resume, return an empty list [] for that section (or empty string for summary), but still keep the field.
Do NOT wrap the JSON in markdown backticks. Do NOT add any commentary outside the JSON.
"""


def parse_resume_structured(resume_text: str) -> Dict[str, Any]:
    """
    调用 LLM 将简历文本解析为结构化信息：教育背景 / 项目 / 实习经历 / 技能 / 论文发表等。
    """
    if not resume_text.strip():
        return {}

    user_prompt = f"""
Here is the raw resume text:

{resume_text}

Please parse it into the requested JSON structure.
"""

    result = call_llm(
        RESUME_PARSE_SYSTEM_PROMPT,
        user_prompt,
        temperature=0.2,
        max_tokens=900,
    )

    # call_llm 已经负责 JSON 解析和错误兜底，这里直接返回
    if isinstance(result, dict):
        return result
    return {}

