from llm_client import call_llm
from prompts import PROFESSOR_SYSTEM_PROMPT, INTERNSHIP_SYSTEM_PROMPT


def generate_professor_email(
    user_background,
    professor_name,
    professor_research,
    highlights,
    tone,
    email_type,
    email_language,
    followup_context="",
):
    user_prompt = f"""
Applicant Background:
{user_background}

Professor Name:
{professor_name}

Professor Research / Lab Info:
{professor_research}

Key Points to Emphasize:
{highlights}

Tone:
{tone}

Email Type:
{email_type}

Preferred Language:
{email_language}

Follow-up Context (if any):
{followup_context}

Please generate:
1. A personalized email subject line
2. A professor outreach email (first-time or follow-up, consistent with Email Type)
3. Three match points between the applicant and the professor's research
"""
    return call_llm(PROFESSOR_SYSTEM_PROMPT, user_prompt)


def generate_professor_batch_emails(
    user_background,
    professor_list,
    highlights,
    tone,
    email_type,
    email_language,
):
    user_prompt = f"""
You are given an applicant's background and a list of multiple professors.
For EACH professor, generate a separate outreach email and analysis.

Applicant Background:
{user_background}

Professor List (raw input, may contain multiple professors one after another):
{professor_list}

Key Points to Emphasize (global):
{highlights}

Tone:
{tone}

Email Type (applies to all professors):
{email_type}

Preferred Language (applies to all professors):
{email_language}

For EACH professor you can clearly identify from the list, return ONE entry with this JSON structure:

Return ONLY valid JSON in this format:
{{
  "emails": [
    {{
      "target_name": "<professor name>",
      "subject": "<one subject line>",
      "email_body": "<email body>",
      "match_points": ["<match point 1>", "<match point 2>", "<match point 3>"],
      "strongest_fit": [
        "What experiences/points are the strongest fit and should be highlighted in the email"
      ],
      "missing_points": [
        "Where the applicant's background does not fully match the professor's research or expectations"
      ],
      "suggestion": {{
        "emphasize": [
          "Concrete suggestions on which parts of the background to emphasize more in the email"
        ],
        "avoid": [
          "Concrete suggestions on what to avoid mentioning or over-emphasizing in the email"
        ]
      }}
    }}
  ]
}}

Do NOT wrap the JSON in markdown backticks. Do NOT add extra commentary outside the JSON.
"""
    return call_llm(PROFESSOR_SYSTEM_PROMPT, user_prompt)


def generate_internship_email(
    user_background,
    company_role,
    job_description,
    highlights,
    tone,
    email_type,
    email_language,
    followup_context="",
):
    user_prompt = f"""
Applicant Background:
{user_background}

Company / Role:
{company_role}

Job Description:
{job_description}

Key Points to Emphasize:
{highlights}

Tone:
{tone}

Email Type:
{email_type}

Preferred Language:
{email_language}

Follow-up Context (if any):
{followup_context}

Please generate:
1. A personalized email subject line
2. An internship application email (first-time or follow-up, consistent with Email Type)
3. Three match points between the applicant and the role
"""
    return call_llm(INTERNSHIP_SYSTEM_PROMPT, user_prompt)


def generate_internship_batch_emails(
    user_background,
    role_list,
    highlights,
    tone,
    email_type,
    email_language,
):
    user_prompt = f"""
You are given an applicant's background and a list of multiple internship roles.
For EACH role, generate a separate application email and analysis.

Applicant Background:
{user_background}

Role List (raw input, may contain multiple roles one after another):
{role_list}

Key Points to Emphasize (global):
{highlights}

Tone:
{tone}

Email Type (applies to all roles):
{email_type}

Preferred Language (applies to all roles):
{email_language}

For EACH role you can clearly identify from the list, return ONE entry with this JSON structure:

Return ONLY valid JSON in this format:
{{
  "emails": [
    {{
      "target_name": "<company / role>",
      "subject": "<one subject line>",
      "email_body": "<email body>",
      "match_points": ["<match point 1>", "<match point 2>", "<match point 3>"],
      "strongest_fit": [
        "What experiences/points are the strongest fit and should be highlighted in the email"
      ],
      "missing_points": [
        "Where the applicant's background does not fully match the role requirements"
      ],
      "suggestion": {{
        "emphasize": [
          "Concrete suggestions on which parts of the background to emphasize more in the email"
        ],
        "avoid": [
          "Concrete suggestions on what to avoid mentioning or over-emphasizing in the email"
        ]
      }}
    }}
  ]
}}

Do NOT wrap the JSON in markdown backticks. Do NOT add extra commentary outside the JSON.
"""
    return call_llm(INTERNSHIP_SYSTEM_PROMPT, user_prompt)