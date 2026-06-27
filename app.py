import streamlit as st
st.set_page_config(
    page_title="Smart Email Assistant",
    page_icon="📧",
    layout="wide"
)
with st.sidebar:
    st.title(" Smart Email Assistant")
    st.write("AI-powered Inbox Manager")

    st.markdown("---")

    st.info("""
Features:
- Email Summarization
- Voice Reading
- Important Email Detection
- Gmail Integration
- Auto-reply suggestion            
""")
import imaplib
import email
from email.header import decode_header
import pyttsx3
import re
import time

from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.lsa import LsaSummarizer   


# -----------------------------
# Voice Engine
# -----------------------------
engine = pyttsx3.init()
engine.setProperty('rate', 130)

def speak(text):
    try:
        engine.stop()   # stop previous voice loop
        engine.say(text)
        engine.runAndWait()

    except Exception as e:
        print("Voice Error:", e)

# -----------------------------
# Clean Text
# -----------------------------
def clean_text(text):
    text = re.sub(r'<.*?>', '', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

# -----------------------------
# Summarization
# -----------------------------
def summarize_text(text):
    try:
        parser = PlaintextParser.from_string(text, Tokenizer("english"))
        summarizer = LsaSummarizer()

        summary = summarizer(parser.document, 2)

        final_summary = " ".join([str(sentence) for sentence in summary])

        return final_summary

    except:
        return text[:120]
def detect_priority(text):

    important_keywords = [
        "urgent",
        "important",
        "meeting",
        "deadline",
        "interview",
        "payment",
        "exam",
        "project",
        "job",
        "offer",
        "alert",
        "invoice"
    ]

    text = text.lower()

    for word in important_keywords:
        if word in text:
            return "IMPORTANT"

    return "Normal"   

# -----------------------------
# Streamlit UI
# -----------------------------
st.set_page_config(page_title="Smart Email Assistant")
st.markdown("""
<style>
.stButton>button {
    background-color: #00ADB5;
    color: white;
    border-radius: 10px;
    height: 3em;
    width: 100%;
    font-size: 18px;
}

.stTextInput>div>div>input {
    border-radius: 10px;
}

.css-1d391kg {
    background-color: #111;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
# Smart Email Assistant
### AI-powered Email Reader & Summarizer
""")
st.write("AI-powered Email Reader & Summarizer")

# -----------------------------
# User Inputs
# -----------------------------
email_user = st.text_input("Enter Gmail")
email_pass = st.text_input("Enter App Password", type="password")
voice_enabled = st.checkbox("Enable Voice Reading")
def generate_reply(text):

    text = text.lower()

    if "interview" in text:
        return "Thank you for the interview invitation. I am available and looking forward to it."

    elif "meeting" in text:
        return "Thank you for the meeting update. I will attend the meeting."

    elif "payment" in text:
        return "Thank you for the payment information. I will review it shortly."

    elif "project" in text:
        return "Thank you for the project update. I will check the details and respond soon."

    elif "job" in text:
        return "Thank you for the opportunity. I am interested and would like to know more."

    else:
        return "Thank you for your email. I will get back to you soon." 

# -----------------------------
# Button
# -----------------------------
if st.button("Check Unread Emails"):

    try:
        # Connect Gmail
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(email_user, email_pass)

        mail.select("inbox")

        status, messages = mail.search(None, "UNSEEN")

        email_ids = messages[0].split()

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Unread Emails", len(email_ids))

        with col2:
             st.metric(" AI Status", "Active")
        for num in email_ids:

            status, msg_data = mail.fetch(num, "(RFC822)")

            for response in msg_data:

                if isinstance(response, tuple):

                    msg = email.message_from_bytes(response[1])

                    # Subject
                    subject, encoding = decode_header(msg["Subject"])[0]

                    if isinstance(subject, bytes):
                        subject = subject.decode(encoding if encoding else "utf-8")

                    # Sender
                    from_ = msg.get("From")

                    # Extract Body
                    body = ""

                    if msg.is_multipart():

                        for part in msg.walk():

                            content_type = part.get_content_type()
                            content_disposition = str(part.get("Content-Disposition"))

                            if content_type == "text/plain" and "attachment" not in content_disposition:

                                try:
                                    body = part.get_payload(decode=True).decode(errors="ignore")
                                    break

                                except:
                                    pass

                    else:
                        body = msg.get_payload(decode=True).decode(errors="ignore")

                    # Clean Body
                    clean_body = clean_text(body)

                    # Summary
                    summary = summarize_text(clean_body)
                    priority = detect_priority(clean_body)
                    reply = generate_reply(clean_body)

                    # Display
                    st.subheader(" Email")
                    st.write("**From:**", from_)
                    st.write("**Subject:**", subject)
                if priority == "IMPORTANT":
                   st.error(f" Priority: {priority}")
                else:
                    st.success(f" Priority: {priority}")  
                    #AI summary  
                    st.markdown("###  AI Summary")
                    st.success(summary)
                    #AI reply
                    st.markdown("### Suggested Reply")
                    st.text_area(
                        "Generated Reply",
                          reply, 
                          height=120,
                          key=num
                          )

                    # Voice
                    speak(f"New email from {from_}")
                    speak(f"Subject {subject}")
                if priority == "IMPORTANT":
                    speak("Warning. Important email detected.")    
                if voice_enabled:
                   speak(summary)    

        mail.logout()

    except Exception as e:
        st.error(f"Error: {e}")
        