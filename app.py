import streamlit as st
from generators import (
    generate_professor_email,
    generate_internship_email,
    generate_professor_batch_emails,
    generate_internship_batch_emails,
)
from resume_parser import extract_text_from_pdf, parse_resume_structured
from web_utils import fetch_page_text, summarize_professor_research_from_site
from application_store import (
    load_applications,
    save_applications,
    upsert_application,
)

st.set_page_config(page_title="ApplyMate", layout="wide")

st.title("ApplyMate")
st.subheader("Research & Internship Outreach Assistant")

page = st.sidebar.radio(
    "Page",
    ["Email Assistant", "Application Dashboard"],
)


if page == "Email Assistant":
    mode = st.selectbox(
        "Choose Application Type",
        ["Professor Outreach", "Internship Application"]
    )

    batch_mode = st.checkbox("Batch mode: multiple professors / roles")

    email_type = st.selectbox(
        "Email Type",
        ["First Email", "Follow-up Email"]
    )

    email_language = st.selectbox(
        "Email Language",
        ["English", "Chinese"]
    )

    col1, col2 = st.columns(2)

    professor_site_content = ""

    with col1:
    st.markdown("### Input Information")

    uploaded_resume = st.file_uploader(
        "Upload your resume (PDF, optional)",
        type=["pdf"],
        accept_multiple_files=False,
    )

    resume_text = ""
    resume_structured = {}
    resume_summary = ""
    if uploaded_resume is not None:
        with st.spinner("Parsing resume PDF..."):
            resume_text = extract_text_from_pdf(uploaded_resume)
            if resume_text:
                resume_structured = parse_resume_structured(resume_text)
                if isinstance(resume_structured, dict):
                    resume_summary = resume_structured.get("summary", "") or ""

    user_background_placeholder = (
        "Example: I am a first-year PhD student in Control Science at Tongji University. "
        "My research focuses on time series forecasting, representation learning, and "
        "physical-AI methods for energy forecasting..."
    )

    # 优先使用结构化解析得到的 summary，若解析失败则回退到原始简历文本
    initial_background = resume_summary or resume_text or ""

    user_background = st.text_area(
        "Your Background",
        height=220,
        value=initial_background,
        placeholder=user_background_placeholder,
    )

    if resume_structured:
        with st.expander("Parsed Resume (structured view)", expanded=False):
            education = resume_structured.get("education", [])
            projects = resume_structured.get("projects", [])
            experience = resume_structured.get("experience", [])
            skills = resume_structured.get("skills", [])
            publications = resume_structured.get("publications", [])
            research_areas = resume_structured.get("research_areas", [])
            summary = resume_structured.get("summary", "")

            if summary:
                st.markdown("**Summary**")
                st.write(summary)

            if education:
                st.markdown("**Education**")
                for edu in education:
                    school = edu.get("school", "")
                    degree = edu.get("degree", "")
                    major = edu.get("major", "")
                    time = edu.get("start_end", "")
                    highlights = edu.get("highlights", [])
                    line = " - ".join(filter(None, [school, degree, major, time]))
                    if line:
                        st.markdown(f"- {line}")
                    for h in highlights or []:
                        st.markdown(f"  - {h}")

            if experience:
                st.markdown("**Experience / Internships**")
                for exp in experience:
                    company = exp.get("company", "")
                    position = exp.get("position", "")
                    time = exp.get("time", "")
                    desc = exp.get("description", "")
                    highlights = exp.get("highlights", [])
                    title = " - ".join(filter(None, [company, position, time]))
                    if title:
                        st.markdown(f"- {title}")
                    if desc:
                        st.markdown(f"  - {desc}")
                    for h in highlights or []:
                        st.markdown(f"  - {h}")

            if projects:
                st.markdown("**Projects**")
                for proj in projects:
                    name = proj.get("name", "")
                    role = proj.get("role", "")
                    time = proj.get("time", "")
                    desc = proj.get("description", "")
                    highlights = proj.get("highlights", [])
                    title = " - ".join(filter(None, [name, role, time]))
                    if title:
                        st.markdown(f"- {title}")
                    if desc:
                        st.markdown(f"  - {desc}")
                    for h in highlights or []:
                        st.markdown(f"  - {h}")

            if skills:
                st.markdown("**Skills**")
                if isinstance(skills, list):
                    st.markdown(", ".join(skills))
                else:
                    st.markdown(str(skills))

            if research_areas:
                st.markdown("**Research Areas / Interests**")
                if isinstance(research_areas, list):
                    for area in research_areas:
                        st.markdown(f"- {area}")
                else:
                    st.markdown(f"- {research_areas}")

            if publications:
                st.markdown("**Publications**")
                for pub in publications:
                    title = pub.get("title", "")
                    venue = pub.get("venue", "")
                    year = pub.get("year", "")
                    authors = pub.get("authors", "")
                    line = " - ".join(filter(None, [title, venue, year]))
                    if line:
                        st.markdown(f"- {line}")
                    if authors:
                        st.markdown(f"  - Authors: {authors}")

    # 如果解析出了研究方向，就给强调点一个合理的默认值，用户可以继续修改
    auto_highlights = ""
    if "research_areas" in locals() and research_areas:
        if isinstance(research_areas, list):
            auto_highlights = "; ".join(research_areas)
        else:
            auto_highlights = str(research_areas)

    highlights = st.text_area(
        "Key Points to Emphasize",
        height=120,
        value=auto_highlights,
        placeholder="Example: strong research fit, practical project experience, publication/paper writing, interest in industrial AI..."
    )

    tone = st.selectbox(
        "Tone",
        ["Formal", "Concise", "Warm"]
    )

    followup_context = ""
    batch_input = ""

    if mode == "Professor Outreach":
        if batch_mode:
            batch_input = st.text_area(
                "Professor List (batch)",
                height=260,
                placeholder=(
                    "Format example (one professor after another):\n"
                    "Professor:\n"
                    "Name: Prof. XXX\n"
                    "Research: ...\n"
                    "\n"
                    "Professor:\n"
                    "Name: Prof. YYY\n"
                    "Research: ...\n"
                    "\n"
                    "Use clear structure so the model can distinguish different professors."
                ),
            )
        else:
            professor_name = st.text_input("Professor Name")
            professor_website = st.text_input(
                "Professor / Lab Website URL (optional)"
            )

            professor_site_content = ""
            auto_professor_research = ""
            if professor_website:
                with st.spinner("Fetching professor website..."):
                    professor_site_content = fetch_page_text(professor_website)

                if professor_site_content:
                    # 用 LLM 从网页文本中提炼一段精简的研究方向简介，自动填充
                    with st.spinner("Summarizing professor research from website..."):
                        summary_data = summarize_professor_research_from_site(
                            professor_site_content,
                            preferred_language=email_language,
                        )
                    if isinstance(summary_data, dict):
                        auto_professor_research = summary_data.get("research_info", "") or ""

                    with st.expander(
                        "Fetched Professor Website Content (read-only)",
                        expanded=False,
                    ):
                        st.text_area(
                            "Website Text",
                            value=professor_site_content[:4000],
                            height=220,
                            disabled=True,
                        )
                else:
                    st.info(
                        "Could not fetch content from the provided URL. "
                        "You can paste key information manually below."
                    )

            professor_research = st.text_area(
                "Professor Research / Lab Info",
                height=180,
                value=auto_professor_research,
                placeholder="Paste the professor's research interests, lab description, or project directions here...",
            )

        if email_type == "Follow-up Email":
            followup_context = st.text_area(
                "Follow-up Context / Previous Communication (optional)",
                height=160,
                placeholder="Example: previous email you sent, professor's reply or no-reply situation, updates since last contact..."
            )

        generate = st.button("Generate Email")

    else:
        if batch_mode:
            batch_input = st.text_area(
                "Role List (batch)",
                height=260,
                placeholder=(
                    "Format example (one role after another):\n"
                    "Role:\n"
                    "Company / Role: Company A - Data Science Intern\n"
                    "Job Description: ...\n"
                    "\n"
                    "Role:\n"
                    "Company / Role: Company B - ML Engineer Intern\n"
                    "Job Description: ...\n"
                    "\n"
                    "Use clear structure so the model can distinguish different roles."
                ),
            )
        else:
            company_role = st.text_input("Company / Role")
            job_description = st.text_area(
                "Job Description",
                height=180,
                placeholder="Paste the internship job description here..."
            )

        if email_type == "Follow-up Email":
            followup_context = st.text_area(
                "Follow-up Context / Previous Communication (optional)",
                height=160,
                placeholder="Example: previous email you sent, HR/manager's reply or no-reply situation, updates since last application..."
            )

        generate = st.button("Generate Email")

    with col2:
        st.markdown("### Generated Output")

        if generate:
            with st.spinner("Generating..."):
                if mode == "Professor Outreach":
                    if batch_mode:
                        result = generate_professor_batch_emails(
                            user_background=user_background,
                            professor_list=batch_input,
                            highlights=highlights,
                            tone=tone,
                            email_type=email_type,
                            email_language=email_language,
                        )
                    else:
                        combined_professor_research = professor_research
                        if professor_site_content:
                            base = professor_research or ""
                            combined_professor_research = (
                                base
                                + "\n\n[Website Content]\n"
                                + professor_site_content
                            )

                        result = generate_professor_email(
                            user_background=user_background,
                            professor_name=professor_name,
                            professor_research=combined_professor_research,
                            highlights=highlights,
                            tone=tone,
                            email_type=email_type,
                            email_language=email_language,
                            followup_context=followup_context,
                        )
                else:
                    if batch_mode:
                        result = generate_internship_batch_emails(
                            user_background=user_background,
                            role_list=batch_input,
                            highlights=highlights,
                            tone=tone,
                            email_type=email_type,
                            email_language=email_language,
                        )
                    else:
                        result = generate_internship_email(
                            user_background=user_background,
                            company_role=company_role,
                            job_description=job_description,
                            highlights=highlights,
                            tone=tone,
                            email_type=email_type,
                            email_language=email_language,
                            followup_context=followup_context,
                        )

            if "error" in result:
                st.error(result["error"])
            else:
                emails = None
                if isinstance(result, dict) and isinstance(result.get("emails"), list):
                    emails = result["emails"]

                def render_email_block(email_data, title_suffix=""):
                    subject = email_data.get("subject", "")
                    email_body = email_data.get("email_body", "")
                    match_points = email_data.get("match_points", [])
                    strongest_fit = email_data.get("strongest_fit", [])
                    missing_points = email_data.get("missing_points", [])
                    suggestion = email_data.get("suggestion", {}) or {}

                    if title_suffix:
                        st.markdown(f"### Email {title_suffix}")

                    st.markdown("#### Subject")
                    st.text_input(
                        "Email Subject",
                        value=subject,
                        disabled=True,
                    )

                    st.markdown("#### Email Body")
                    st.text_area("Email Draft", value=email_body, height=260)

                    st.markdown("#### Match Points")
                    if isinstance(match_points, list):
                        for i, point in enumerate(match_points, 1):
                            st.markdown(f"**{i}.** {point}")
                    elif match_points:
                        st.write(match_points)

                    st.markdown("#### Match Analysis")

                    if strongest_fit:
                        st.markdown("**Strongest Fit (what to emphasize overall)**")
                        if isinstance(strongest_fit, list):
                            for i, point in enumerate(strongest_fit, 1):
                                st.markdown(f"- {point}")
                        else:
                            st.markdown(f"- {strongest_fit}")

                    if missing_points:
                        st.markdown("**Missing Points / Misalignment**")
                        if isinstance(missing_points, list):
                            for i, point in enumerate(missing_points, 1):
                                st.markdown(f"- {point}")
                        else:
                            st.markdown(f"- {missing_points}")

                    emphasize = suggestion.get("emphasize", [])
                    avoid = suggestion.get("avoid", [])

                    if emphasize or avoid:
                        st.markdown("**Suggestions for this email**")

                    if emphasize:
                        st.markdown("*What to emphasize in the email*")
                        if isinstance(emphasize, list):
                            for i, point in enumerate(emphasize, 1):
                                st.markdown(f"- {point}")
                        else:
                            st.markdown(f"- {emphasize}")

                    if avoid:
                        st.markdown("*What to avoid in the email*")
                        if isinstance(avoid, list):
                            for i, point in enumerate(avoid, 1):
                                st.markdown(f"- {point}")
                        else:
                            st.markdown(f"- {avoid}")

                if emails is not None:
                    for idx, email_data in enumerate(emails, 1):
                        render_email_block(email_data, title_suffix=str(idx))
                else:
                    render_email_block(result)

elif page == "Application Dashboard":
    st.markdown("### Application Dashboard")

    apps = load_applications()

    if apps:
        st.markdown("#### Existing Targets")
        st.dataframe(
            [
                {
                    "ID": app.id,
                    "Type": app.type,
                    "Name": app.name,
                    "Organization": app.organization,
                    "URL": app.url,
                    "Status": app.status,
                    "Last Updated": app.last_updated,
                }
                for app in apps
            ],
            use_container_width=True,
        )
    else:
        st.info("No applications yet. Use the form below to add one.")

    st.markdown("#### Create / Update Target")

    with st.form("application_form"):
        existing_ids = [""] + [app.id for app in apps]
        selected_id = st.selectbox(
            "Select existing ID to edit (or leave empty to create new)",
            options=existing_ids,
        )

        col_a, col_b = st.columns(2)
        with col_a:
            app_type = st.selectbox(
                "Type",
                ["professor", "internship"],
            )
            app_name = st.text_input("Name")
            organization = st.text_input("Organization / School / Company")
        with col_b:
            url = st.text_input("Profile / JD URL")
            status = st.selectbox(
                "Status",
                ["draft", "ready_to_send", "sent", "follow_up_due", "completed"],
            )

        email_language = st.selectbox(
            "Preferred Email Language",
            ["Chinese", "English"],
        )
        email_type = st.selectbox(
            "Default Email Type",
            ["First Email", "Follow-up Email"],
        )
        notes = st.text_area("Notes", height=80)

        submitted = st.form_submit_button("Save Target")

    if submitted:
        if not app_name or not url:
            st.error("Name and URL are required.")
        else:
            apps = upsert_application(
                apps,
                id=selected_id or None,
                type=app_type,  # type: ignore[arg-type]
                name=app_name,
                organization=organization,
                url=url,
                status=status,  # type: ignore[arg-type]
                last_email_subject="",
                last_email_body="",
                email_language=email_language,
                email_type=email_type,
                notes=notes,
            )
            save_applications(apps)
            st.success("Application target saved.")