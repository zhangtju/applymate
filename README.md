## ApplyMate 概览

ApplyMate 是一个围绕「科研 / 教授陶瓷 + 实习岗位申请」场景的智能 Agent：

- **读取并解析简历 PDF**：提取学历、项目、实习、技能、研究方向等结构化信息，生成安全的背景摘要。
- **抓取教授 / 岗位网页**：通过网址自动获取教授主页或岗位 JD 文本，并提炼研究方向 /职位要点。
- **生成中英文首封 / 跟进邮件**：支持 Professor Outreach / Internship Application，两种邮件类型（首封 / Follow-up）和中英文。
- **匹配分析（Match Analysis）**：除了基本匹配点外，还会输出 strongest_fit / missing_points / suggestion，指导你怎么写、写什么、避免什么。
- **Application Dashboard（多目标管理）**：集中管理所有目标教授 / 岗位及其状态，为后续「大 Agent」扩展打基础。

---

## 当前模块与功能

- **`llm_client.py`**：统一的 LLM 调用封装（DeepSeek / OpenAI 兼容），负责 JSON 解析与错误兜底。
- **`prompts.py`**：核心系统提示词，包括：
  - 教授邮件（首封 / 跟进 + 中/英文 + 匹配分析）
  - 实习邮件（首封 / 跟进 + 中/英文 + 匹配分析）
- **`generators.py`**：组合用户输入 + 简历 + 网页信息，构造 prompt，调用 LLM 生成：
  - 单教授 / 单岗位邮件
  - 批量多教授 / 多岗位邮件（emails 数组）
- **`resume_parser.py`**：
  - `extract_text_from_pdf`：从 PDF 中提取原始文本。
  - `parse_resume_structured`：用 LLM 将简历解析为结构化 JSON：education / projects / experience / skills / publications / research_areas / summary。
  - summary 会作为「Your Background」默认值，自动过滤手机号、住址等隐私。
- **`web_utils.py`**：
  - `fetch_page_text`：自动按网页声明 / 探测编码抓取网页正文，避免中文乱码。
  - `summarize_professor_research_from_site`：从教授主页文本中提炼研究方向简介，自动预填 `Professor Research / Lab Info`。
- **`application_store.py`**：
  - 管理 `applications.json` 的读写：`load_applications` / `save_applications`。
  - `upsert_application`：新增或更新一个目标教授 / 岗位（带 id、type、status、notes 等）。
- **`app.py`（Streamlit UI）**：
  - `Email Assistant` 页面：
    - 上传简历 PDF → 解析并展示结构化信息 & 背景摘要。
    - 教授 / 岗位模式切换，首封 / Follow-up，语言选择。
    - 支持 batch 模式，一次生成多封邮件 + 各自的匹配分析。
    - 教授模式下支持输入主页 URL，自动抓取 & 总结研究方向并预填。
  - `Application Dashboard` 页面：
    - 列表展示当前所有目标（教授 / 岗位）的基本信息与状态。
    - 提供表单创建 / 更新目标（写入 `applications.json`）。

---

## 如何运行

1. 安装依赖（建议使用虚拟环境）：

```bash
py -m pip install -r requirements.txt
```

2. 配置环境变量 `.env`（示例）：

```bash
OPENAI_API_KEY=your_api_key_here
OPENAI_BASE_URL=https://api.deepseek.com
MODEL_NAME=deepseek-chat
```

3. 启动应用：

```bash
py -m streamlit run app.py
```

在浏览器中打开提示的本地地址即可使用。

---

## 使用方式概览

### 1. Email Assistant 页面

- 上传简历（PDF，可选）：自动解析并展示结构化信息和背景摘要。
- 选择模式：`Professor Outreach` 或 `Internship Application`。
- 选择邮件类型：`First Email` 或 `Follow-up Email`。
- 选择语言：`English` 或 `Chinese`。
- 教授模式：
  - 可填 `Professor / Lab Website URL`，自动抓取并总结研究方向，预填到 `Professor Research / Lab Info`。
- 实习模式：
  - 手动粘贴或未来扩展为通过 JD URL 自动抓取。
- 点击 `Generate Email`：
  - 生成邮件标题 / 正文、匹配点和详细的匹配分析。

### 2. Application Dashboard 页面（Agent 壳）

- 查看当前所有目标教授 / 岗位：
  - ID / Type / Name / Organization / URL / Status / Last Updated。
- 新增 / 编辑目标：
  - 选择类型（professor / internship）
  - 填写名称、机构、URL、状态、语言偏好、默认邮件类型和备注
  - 保存后写入 `applications.json`，为后续批量处理与自动规划提供持久化状态。

---

## 后续扩展方向（留档）

未来你可以在此基础上逐步增强 Agent 能力，并同步更新本 README：

- **与 Email Assistant 更深集成**：
  - 在生成邮件后，一键将结果写入对应的 application 记录（last_email_subject / last_email_body）。
  - 从 Dashboard 选中目标，反向跳转到 Email Assistant 自动填充相关字段。
- **自动规划与多轮对话**：
  - 增加高层指令入口，让 LLM 读 `applications.json` 后规划接下来的动作（谁先写信、谁该 follow-up）。
  - 引入「对话记忆」，让 Agent 记住你的偏好与历史反馈。
- **更强的信息抓取与 RAG**：
  - 支持岗位 JD URL 抓取与总结。
  - 引入 RAG，对教授论文 / 公司项目做更深入检索与引用。

随着你不断增加功能，可以在本 README 中补充：

- 新增的模块 / 工具说明
- 新的使用示例（比如完整的「10 位教授申请流水线」操作指南）
- 对应的 Agent 行为模式（如：planner / executor / critic 等）

