import streamlit as st
import tempfile
import os
from kubernetes import client, config
import smtplib
from email.mime.text import MIMEText
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# AI log analyzer
def analyze_log_with_ai(log_line):
    prompt = f"""
    You are an expert Kubernetes SRE. 
    Analyze the following log and provide:
    1. Category of issue
    2. A short summary
    3. Suggested action
    
    Log: {log_line}
    """
    model = genai.GenerativeModel("gemini-1.5-flash")
    response = model.generate_content(prompt)
    return response.text

# Email Function
def send_mail(subject, body, to_email):
    msg = MIMEText(body, "plain")
    msg["Subject"] = subject
    msg["From"] = os.getenv("EMAIL_USER")
    msg["To"] = to_email

    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.starttls()
        server.login(os.getenv("EMAIL_USER"), os.getenv("EMAIL_PASS"))  # App password
        server.sendmail(os.getenv("EMAIL_USER"), to_email, msg.as_string())

# Load Kubeconfig
def load_kubeconfig(uploaded_file):
    with tempfile.NamedTemporaryFile(delete=False) as temp:
        temp.write(uploaded_file.read())
        temp_path = temp.name
    config.load_kube_config(config_file=temp_path)
    return client.CoreV1Api()

# List Pods
def list_pods(api, namespace="default"):
    pods = api.list_namespaced_pod(namespace)
    return [pod.metadata.name for pod in pods.items]

# Stream Logs + AI Alerts
def stream_logs(api, pod_name, namespace, to_email):
    logs = api.read_namespaced_pod_log(
        name=pod_name,
        namespace=namespace,
        follow=True,
        _preload_content=False
    )
    for line in logs.stream():
        log_line = line.decode("utf-8").strip()
        yield log_line

        if "ERROR" in log_line or "Exception" in log_line:
            # AI Analysis
            ai_summary = analyze_log_with_ai(log_line)

            # Fine-tuned Email
            email_body = f"""
🚨 AI-Detected Error in Kubernetes Pod

📍 Pod: {pod_name}
📍 Namespace: {namespace}

🔎 AI Analysis:
{ai_summary}

📝 Raw Log:
{log_line}
            """
            send_mail(
                subject=f"[ALERT] AI Error Report - {pod_name}",
                body=email_body,
                to_email=to_email
            )

# 🎛️ Streamlit UI
def main():
    st.title("🤖 AI Kubernetes Log Monitor with Smart Alerts")

    st.sidebar.header("Upload Kubeconfig")
    kube_file = st.sidebar.file_uploader("Upload kubeconfig", type=["yaml", "yml"])

    namespace = st.sidebar.text_input("Namespace", value="default")
    to_email = st.sidebar.text_input("Alert Email", value="your_email@example.com")

    if kube_file:
        api = load_kubeconfig(kube_file)
        st.sidebar.success("✅ Kubeconfig Loaded")

        pods = list_pods(api, namespace)
        selected_pod = st.selectbox("Select Pod", pods)

        if st.button("Start Monitoring Logs"):
            st.write(f"📡 Streaming logs for pod: **{selected_pod}** ...")
            log_box = st.empty()

            for log_line in stream_logs(api, selected_pod, namespace, to_email):
                log_box.text(log_line)  # Live updating logs

if __name__ == "__main__":
    main()