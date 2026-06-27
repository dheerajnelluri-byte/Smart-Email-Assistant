import imaplib
import email
from email.header import decode_header
import pyttsx3
import re
import time
from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.lsa import LsaSummarizer

#  Your credentials
username = "dheerajnelluri@gmail.com"
password = "inrvvljffbhrjvgo"


#  Initialize voice engine
engine = pyttsx3.init()
engine.setProperty('rate', 130)  # slower speech

def speak(text):
    engine.say(text)
    engine.runAndWait()
    time.sleep(0.5)

#  Clean email text
def clean_text(text):
    text = re.sub(r'<.*?>', '', text)   # remove HTML tags
    text = re.sub(r'\s+', ' ', text)    # remove extra spaces
    return text.strip()
def summarize_text(text):
    try:
        parser = PlaintextParser.from_string(text, Tokenizer("english"))
        summarizer = LsaSummarizer()

        summary = summarizer(parser.document, 2)

        final_summary = " ".join([str(sentence) for sentence in summary])

        return final_summary

    except:
        return text[:120]
#  Connect to Gmail
mail = imaplib.IMAP4_SSL("imap.gmail.com")
mail.login(username, password)
mail.select("inbox")

#  Search unread emails
status, messages = mail.search(None, "UNSEEN")
email_ids = messages[0].split()

print(" Unread Emails:", len(email_ids))
print("="*50)

for num in email_ids:
    status, msg_data = mail.fetch(num, "(RFC822)")

    for response in msg_data:
        if isinstance(response, tuple):
            msg = email.message_from_bytes(response[1])

            #  Decode subject
            subject, encoding = decode_header(msg["Subject"])[0]
            if isinstance(subject, bytes):
                subject = subject.decode(encoding if encoding else "utf-8")

            #  Sender
            from_ = msg.get("From")

            print(" From:", from_)
            print(" Subject:", subject)

            speak("New email received")
            speak(f"From {from_}")
            speak(f"Subject {subject}")

            #  Extract body (FIXED VERSION)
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

            #  Clean + Speak
            if body:
                clean_body = clean_text(body)

                print(" Body:", clean_body[:200])
                print("="*50)

                speak("Email content")
                summary = summarize_text(clean_body)

                print(" Summary:", summary)
                speak("Summary of the email")
                speak(summary)

            else:
                print(" No readable body found")
                speak("No readable content found in this email")

#  Logout
mail.logout()