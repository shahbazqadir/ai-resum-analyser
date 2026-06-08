from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
import os, json, re, threading, time
from datetime import datetime, timedelta
from werkzeug.utils import secure_filename
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from resume_parser import parse_resume
from ai_matcher import analyze_match
from config import Config

app = Flask(__name__)
app.secret_key = "resume_analyser_secret_2024"
app.config.from_object(Config)

UPLOAD_FOLDER = "uploads"
RESULTS_FILE = "results/analysis_results.json"
JOB_CONFIG_FILE = "results/job_config.json"
ALLOWED_EXTENSIONS = {"pdf", "docx", "txt", "doc"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs("results", exist_ok=True)

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def load_results():
    if os.path.exists(RESULTS_FILE):
        with open(RESULTS_FILE, "r") as f:
            return json.load(f)
    return []

def save_results(results):
    with open(RESULTS_FILE, "w") as f:
        json.dump(results, f, indent=2)

def load_job_config():
    if os.path.exists(JOB_CONFIG_FILE):
        with open(JOB_CONFIG_FILE, "r") as f:
            return json.load(f)
    return {"title": "", "description": "", "required_skills": [], "experience_years": 0, "education": "", "threshold": 60}

def save_job_config(config):
    with open(JOB_CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=2)

@app.route("/")
def dashboard():
    results = load_results()
    job_config = load_job_config()
    
    total = len(results)
    qualified = len([r for r in results if r.get("match_score", 0) >= job_config.get("threshold", 60)])
    emailed = len([r for r in results if r.get("email_sent")])
    avg_score = round(sum(r.get("match_score", 0) for r in results) / total, 1) if total else 0
    
    results_sorted = sorted(results, key=lambda x: x.get("match_score", 0), reverse=True)
    
    stats = {
        "total": total,
        "qualified": qualified,
        "emailed": emailed,
        "avg_score": avg_score,
        "pending": qualified - emailed
    }
    
    return render_template("dashboard.html", results=results_sorted, stats=stats, job=job_config)

@app.route("/job-setup", methods=["GET", "POST"])
def job_setup():
    if request.method == "POST":
        data = request.get_json()
        config = {
            "title": data.get("title", ""),
            "description": data.get("description", ""),
            "required_skills": [s.strip() for s in data.get("skills", "").split(",") if s.strip()],
            "experience_years": int(data.get("experience_years", 0)),
            "education": data.get("education", ""),
            "threshold": int(data.get("threshold", 60)),
            "company_name": data.get("company_name", ""),
            "location": data.get("location", ""),
            "salary": data.get("salary", ""),
            "updated_at": datetime.now().isoformat()
        }
        save_job_config(config)
        return jsonify({"success": True, "message": "Job configuration saved!"})
    
    job_config = load_job_config()
    return render_template("job_setup.html", job=job_config)

@app.route("/upload", methods=["POST"])
def upload_resumes():
    if "resumes" not in request.files:
        return jsonify({"error": "No files uploaded"}), 400
    
    files = request.files.getlist("resumes")
    job_config = load_job_config()
    
    if not job_config.get("title"):
        return jsonify({"error": "Please configure job details first!"}), 400
    
    results = load_results()
    processed = []
    
    for file in files:
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            file.save(filepath)
            
            existing = [r for r in results if r.get("filename") == filename]
            if existing:
                continue
            
            try:
                parsed = parse_resume(filepath)
                match_result = analyze_match(parsed, job_config)
                
                result = {
                    "id": len(results) + len(processed) + 1,
                    "filename": filename,
                    "name": parsed.get("name", filename.replace(".pdf", "").replace(".docx", "")),
                    "email": parsed.get("email", ""),
                    "phone": parsed.get("phone", ""),
                    "skills": parsed.get("skills", []),
                    "experience_years": parsed.get("experience_years", 0),
                    "education": parsed.get("education", ""),
                    "match_score": match_result.get("score", 0),
                    "matched_skills": match_result.get("matched_skills", []),
                    "missing_skills": match_result.get("missing_skills", []),
                    "feedback": match_result.get("feedback", ""),
                    "email_sent": False,
                    "email_scheduled": False,
                    "upload_date": datetime.now().isoformat(),
                    "interview_date": None
                }
                
                processed.append(result)
                
            except Exception as e:
                processed.append({
                    "filename": filename,
                    "error": str(e),
                    "match_score": 0,
                    "email_sent": False
                })
    
    results.extend(processed)
    save_results(results)
    
    return jsonify({
        "success": True,
        "processed": len(processed),
        "results": processed
    })

@app.route("/send-emails", methods=["POST"])
def send_emails():
    data = request.get_json()
    candidate_ids = data.get("ids", [])
    email_config = data.get("email_config", {})
    
    results = load_results()
    job_config = load_job_config()
    
    sent_count = 0
    errors = []
    
    interview_date = datetime.now() + timedelta(days=3)
    interview_date_str = interview_date.strftime("%A, %B %d, %Y at %I:%M %p")
    
    for result in results:
        if result.get("id") in candidate_ids and result.get("email") and not result.get("email_sent"):
            try:
                send_interview_email(
                    to_email=result["email"],
                    candidate_name=result.get("name", "Candidate"),
                    job_title=job_config.get("title", "Position"),
                    company_name=job_config.get("company_name", "Our Company"),
                    interview_date=interview_date_str,
                    email_config=email_config,
                    match_score=result.get("match_score", 0)
                )
                result["email_sent"] = True
                result["email_sent_at"] = datetime.now().isoformat()
                result["interview_date"] = interview_date.isoformat()
                sent_count += 1
            except Exception as e:
                errors.append(f"{result.get('name', 'Unknown')}: {str(e)}")
    
    save_results(results)
    
    return jsonify({
        "success": True,
        "sent": sent_count,
        "errors": errors
    })

@app.route("/auto-send", methods=["POST"])
def auto_send():
    data = request.get_json()
    email_config = data.get("email_config", {})
    
    results = load_results()
    job_config = load_job_config()
    threshold = job_config.get("threshold", 60)
    
    qualified_ids = [r["id"] for r in results 
                     if r.get("match_score", 0) >= threshold 
                     and r.get("email") 
                     and not r.get("email_sent")]
    
    if not qualified_ids:
        return jsonify({"success": False, "message": "No qualified candidates to email"})
    
    return send_emails_by_ids(qualified_ids, email_config, results, job_config)

def send_emails_by_ids(ids, email_config, results, job_config):
    sent_count = 0
    errors = []
    interview_date = datetime.now() + timedelta(days=3)
    interview_date_str = interview_date.strftime("%A, %B %d, %Y at %I:%M %p")
    
    for result in results:
        if result.get("id") in ids and not result.get("email_sent"):
            try:
                send_interview_email(
                    to_email=result["email"],
                    candidate_name=result.get("name", "Candidate"),
                    job_title=job_config.get("title", ""),
                    company_name=job_config.get("company_name", "Our Company"),
                    interview_date=interview_date_str,
                    email_config=email_config,
                    match_score=result.get("match_score", 0)
                )
                result["email_sent"] = True
                result["email_sent_at"] = datetime.now().isoformat()
                result["interview_date"] = interview_date.isoformat()
                sent_count += 1
            except Exception as e:
                errors.append(str(e))
    
    save_results(results)
    return jsonify({"success": True, "sent": sent_count, "errors": errors})

def send_interview_email(to_email, candidate_name, job_title, company_name, 
                          interview_date, email_config, match_score):
    sender_email = email_config.get("sender_email", "")
    sender_password = email_config.get("sender_password", "")
    smtp_server = email_config.get("smtp_server", "smtp.gmail.com")
    smtp_port = int(email_config.get("smtp_port", 587))
    
    if not sender_email or not sender_password:
        raise ValueError("Email credentials not configured")
    
    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"Interview Invitation - {job_title} at {company_name}"
    msg["From"] = sender_email
    msg["To"] = to_email
    
    html_body = f"""
    <html>
    <body style="font-family: 'Segoe UI', Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #f8f9fa;">
      <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 40px 30px; border-radius: 12px 12px 0 0;">
        <h1 style="color: white; margin: 0; font-size: 28px;">🎉 Interview Invitation</h1>
        <p style="color: rgba(255,255,255,0.9); margin: 8px 0 0; font-size: 16px;">{company_name}</p>
      </div>
      <div style="background: white; padding: 40px 30px; border-radius: 0 0 12px 12px; box-shadow: 0 4px 20px rgba(0,0,0,0.1);">
        <p style="font-size: 18px; color: #333; margin-top: 0;">Dear <strong>{candidate_name}</strong>,</p>
        <p style="color: #555; line-height: 1.7; font-size: 15px;">
          We are pleased to inform you that after reviewing your resume, you have been shortlisted 
          for the <strong style="color: #667eea;">{job_title}</strong> position at <strong>{company_name}</strong>.
        </p>
        <div style="background: #f0f4ff; border-left: 4px solid #667eea; padding: 20px; border-radius: 8px; margin: 25px 0;">
          <p style="margin: 0; font-size: 14px; color: #666; text-transform: uppercase; letter-spacing: 1px;">Interview Details</p>
          <p style="margin: 8px 0 0; font-size: 22px; font-weight: bold; color: #333;">📅 {interview_date}</p>
        </div>
        <div style="background: #e8f5e9; border-radius: 8px; padding: 15px; margin: 20px 0; text-align: center;">
          <p style="margin: 0; color: #2e7d32; font-size: 14px;">✅ Your profile match score: <strong style="font-size: 20px;">{match_score}%</strong></p>
        </div>
        <p style="color: #555; line-height: 1.7; font-size: 15px;">
          Please reply to this email to confirm your availability or to reschedule if needed.
        </p>
        <p style="color: #555; line-height: 1.7; font-size: 15px;">
          Please bring the following documents:
        </p>
        <ul style="color: #555; line-height: 2; font-size: 15px;">
          <li>Updated Resume / CV</li>
          <li>Educational Certificates</li>
          <li>National ID Card (CNIC)</li>
          <li>Any relevant certifications</li>
        </ul>
        <p style="color: #555; line-height: 1.7; font-size: 15px;">
          We look forward to meeting you!
        </p>
        <div style="border-top: 1px solid #eee; padding-top: 20px; margin-top: 30px;">
          <p style="color: #888; font-size: 13px; margin: 0;">
            Warm Regards,<br>
            <strong style="color: #333;">{company_name}</strong><br>
            HR & Recruitment Team
          </p>
        </div>
      </div>
    </body>
    </html>
    """
    
    msg.attach(MIMEText(html_body, "html"))
    
    with smtplib.SMTP(smtp_server, smtp_port) as server:
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, to_email, msg.as_string())

@app.route("/delete/<int:result_id>", methods=["DELETE"])
def delete_result(result_id):
    results = load_results()
    results = [r for r in results if r.get("id") != result_id]
    save_results(results)
    return jsonify({"success": True})

@app.route("/clear-all", methods=["DELETE"])
def clear_all():
    save_results([])
    return jsonify({"success": True})

@app.route("/export")
def export_results():
    import csv
    import io
    results = load_results()
    
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=[
        "name", "email", "phone", "match_score", 
        "matched_skills", "experience_years", "email_sent", "interview_date"
    ])
    writer.writeheader()
    
    for r in results:
        writer.writerow({
            "name": r.get("name", ""),
            "email": r.get("email", ""),
            "phone": r.get("phone", ""),
            "match_score": r.get("match_score", 0),
            "matched_skills": ", ".join(r.get("matched_skills", [])),
            "experience_years": r.get("experience_years", 0),
            "email_sent": r.get("email_sent", False),
            "interview_date": r.get("interview_date", "")
        })
    
    from flask import Response
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=resume_analysis.csv"}
    )

if __name__ == "__main__":
    app.run(debug=True, port=5000, use_reloader=False, threaded=True)