def analyze_match(parsed_resume, job_config):
    score = 0
    matched_skills = []
    missing_skills = []
    feedback_parts = []

    required_skills = [s.lower() for s in job_config.get("required_skills", [])]
    resume_skills = [s.lower() for s in parsed_resume.get("skills", [])]

    if required_skills:
        for skill in required_skills:
            if any(skill in rs or rs in skill for rs in resume_skills):
                matched_skills.append(skill)
            else:
                missing_skills.append(skill)

        skill_score = (len(matched_skills) / len(required_skills)) * 50
        score += skill_score

        if skill_score >= 40:
            feedback_parts.append(f"Strong skill match ({len(matched_skills)}/{len(required_skills)} skills).")
        elif skill_score >= 20:
            feedback_parts.append(f"Moderate skill match ({len(matched_skills)}/{len(required_skills)} skills).")
        else:
            feedback_parts.append(f"Low skill match ({len(matched_skills)}/{len(required_skills)} skills).")
    else:
        if resume_skills:
            score += 30
            feedback_parts.append(f"Found {len(resume_skills)} skills in resume.")

    req_exp = job_config.get("experience_years", 0)
    resume_exp = parsed_resume.get("experience_years", 0)

    if req_exp > 0:
        if resume_exp >= req_exp:
            exp_score = 30
            feedback_parts.append(f"Experience: {resume_exp} yrs (required: {req_exp} yrs) ✓")
        elif resume_exp >= req_exp * 0.7:
            exp_score = 20
            feedback_parts.append(f"Experience: {resume_exp} yrs (slightly below {req_exp} yrs required).")
        elif resume_exp > 0:
            exp_score = 10
            feedback_parts.append(f"Experience: {resume_exp} yrs (required: {req_exp} yrs).")
        else:
            exp_score = 0
            feedback_parts.append("Experience: Not clearly mentioned.")
        score += exp_score
    else:
        score += 20
        feedback_parts.append("No specific experience requirement.")

    req_edu = job_config.get("education", "").lower()
    resume_edu = parsed_resume.get("education", "").lower()

    if req_edu and req_edu != "any":
        edu_keywords = req_edu.split()
        if any(kw in resume_edu for kw in edu_keywords if len(kw) > 3):
            score += 15
            feedback_parts.append("Education requirement met ✓")
        elif resume_edu and resume_edu != "not specified":
            score += 7
            feedback_parts.append("Some education listed but may not fully match.")
        else:
            feedback_parts.append("Education details not found.")
    else:
        score += 10
        feedback_parts.append("No specific education requirement.")

    if parsed_resume.get("email"):
        score += 5

    score = min(round(score), 100)
    feedback = " ".join(feedback_parts)

    return {
        "score": score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "feedback": feedback
    }
