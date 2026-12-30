"""
generate_fake_emails.py
-----------------------

This script generates a small synthetic dataset of people and email messages.
Each person is represented by a dictionary with a unique `person_id`, a name,
an email address, and a role. Each email is represented by a dictionary with
a unique `email_id`, the IDs of the sender and receiver, a subject, body,
tone, intent type, a thread identifier, a timestamp and an embedding. The
embedding is computed using the HuggingFace sentence‑transformers model
``all-MiniLM-L6-v2`` which maps sentences into a 384‑dimensional dense vector
space. The embeddings are stored as lists of floats,
so the resulting JSON files are portable and can be loaded directly into a
graph database later.

To run this script, install the sentence-transformers library via
``pip install sentence-transformers`` and then execute the script with
``python src/generate_fake_emails.py`` from the project root. The script
will output two files under a ``data`` directory at the project root:
``fake_people.json`` and ``fake_emails.json``.
"""

from __future__ import annotations

import json
import random
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List

from sentence_transformers import SentenceTransformer


def generate_people(num_people: int = 25) -> List[Dict[str, str]]:
    """Generate a list of synthetic people."""
    first_names = [
        "Aarav", "Priya", "Naman", "Isha", "Rahul", "Sanya", "Vikram",
        "Anika", "Kiran", "Meera", "Dev", "Kavya", "Ayaan", "Riya", "Neeraj",
        "Tara", "Shiv", "Vanya", "Omar", "Leela", "Rohan", "Gauri", "Aditya",
        "Maya", "Kabir",
    ]
    last_names = [
        "Sharma", "Patel", "Chanana", "Khan", "Das", "Singh", "Verma",
        "Kapoor", "Reddy", "Gupta", "Nair", "Malik", "Chopra", "Mehta",
        "Jain", "Aggarwal", "Gill", "Iyer", "Rastogi", "Bhatia", "Menon",
        "Chandra", "Joshi", "Desai", "Rao",
    ]
    roles = [
        "Founder", "Engineer", "Student", "Investor", "Mentor", "Manager",
        "Analyst", "Product", "Designer", "Intern",
    ]

    people = []
    for i in range(num_people):
        first = random.choice(first_names)
        last = random.choice(last_names)
        name = f"{first} {last}"
        person_id = f"person_{i+1:03d}"
        email = f"{first.lower()}.{last.lower()}@example.com"
        role = random.choice(roles)
        people.append({
            "person_id": person_id,
            "name": name,
            "email": email,
            "role": role,
        })
    return people


def generate_email_templates() -> Dict[str, Dict[str, List[str]]]:
    """Define email intent templates with subject and body patterns."""
    return {
        "warm_intro": {
            "subjects": ["Introduction request", "Connecting two friends", "Warm intro needed"],
            "bodies": [
                "Hi {{receiver}}, I hope you’re well! I’d like to introduce you to {{other}}. They’re working on something that could be interesting to you. Let me know if you’d be open to a quick chat.",
                "Hey {{receiver}}, I wanted to connect you with {{other}}—they’ve been doing some great work in your field. Thought it could be mutually beneficial.",
                "Hello {{receiver}}, reaching out to see if you’d be willing to meet {{other}}. I think you both would have a lot to discuss given your similar interests.",
            ],
        },
        "mentorship_ask": {
            "subjects": ["Request for mentorship", "Seeking advice", "Looking for guidance"],
            "bodies": [
                "Hi {{receiver}}, I admire your work in {{field}}. I’m just starting out and would appreciate any mentorship or advice you can offer.",
                "Hello {{receiver}}, I’ve been following your career and I’m hoping to learn from your experience. Would you be open to mentoring me?",
                "Dear {{receiver}}, I’m exploring opportunities in {{field}} and would love to hear about your journey. Could we set up a time to chat?",
            ],
        },
        "investor_update": {
            "subjects": ["Monthly investor update", "Quarterly progress report", "Latest milestones and next steps"],
            "bodies": [
                "Dear {{receiver}}, here’s our monthly update: we’ve achieved X, launched Y, and are now focusing on Z. Thank you for your continued support.",
                "Hi {{receiver}}, I wanted to share our latest progress: revenue has grown by A%, our user base is now at B, and we have exciting plans for next quarter.",
                "Greetings {{receiver}}, this quarter we hit several milestones: product launch, team expansion, and closing of key partnerships. We appreciate your trust in us.",
            ],
        },
        "hiring_referral": {
            "subjects": ["Referral request", "Looking for a referral", "Seeking introduction for a role"],
            "bodies": [
                "Hi {{receiver}}, I’m applying for a role at {{company}} and noticed you’re connected with the hiring manager. Would you be willing to refer me?",
                "Hey {{receiver}}, I’m excited about an opportunity at {{company}} and would appreciate an introduction if you know the team.",
                "Hello {{receiver}}, I’m exploring roles at {{company}} and was hoping you could provide a referral or some insight.",
            ],
        },
        "product_feedback": {
            "subjects": ["Feedback on your product", "Product suggestions", "Insights from using your service"],
            "bodies": [
                "Hi {{receiver}}, I’ve been using your product for a few weeks. Overall I like it, but I have some thoughts on how it could improve. Are you open to feedback?",
                "Hello {{receiver}}, as a customer I wanted to share some suggestions that could enhance the user experience.",
                "Hey {{receiver}}, I appreciate the work you’ve put into the product. I’ve noticed a few issues that could be refined; happy to discuss them.",
            ],
        },
        "bug_escalation": {
            "subjects": ["Urgent bug report", "Critical issue encountered", "System failure alert"],
            "bodies": [
                "Hi {{receiver}}, we’ve encountered a critical bug in the latest release. The system crashes when performing X. This needs immediate attention.",
                "Hello {{receiver}}, there’s a severe issue causing data corruption under certain conditions. Please prioritize investigation and resolution.",
                "Hey {{receiver}}, during testing we discovered a blocker bug that prevents users from completing checkout. Can you look into this right away?",
            ],
        },
        "sales_outreach": {
            "subjects": ["Exploring partnership", "Business collaboration inquiry", "Proposal for collaboration"],
            "bodies": [
                "Hi {{receiver}}, I represent {{company}}, and we’re interested in partnering to bring value to both our customers. Could we set up a meeting to discuss?",
                "Hello {{receiver}}, I’d like to explore potential collaboration opportunities between our companies. Let me know if you’re available for a quick chat.",
                "Hey {{receiver}}, I believe there’s a strong alignment between {{company}} and your offerings. I’d love to discuss a possible partnership.",
            ],
        },
        "collaboration": {
            "subjects": ["Collaboration idea", "Project proposal", "Partnership suggestion"],
            "bodies": [
                "Hi {{receiver}}, I have an idea for a joint project that could benefit both of us. Are you free to talk sometime this week?",
                "Hello {{receiver}}, I’ve been thinking about a collaboration that leverages both our strengths. Let me know if you’re open to exploring it.",
                "Hey {{receiver}}, I’d like to propose a partnership that I believe could be mutually advantageous. Can we discuss details soon?",
            ],
        },
        "follow_up": {
            "subjects": ["Just checking in", "Following up on our last conversation", "Reminder about our pending item"],
            "bodies": [
                "Hi {{receiver}}, I wanted to follow up on our previous chat. Do you have any updates on the next steps?",
                "Hey {{receiver}}, just checking in to see if you had a chance to review the document I sent.",
                "Hello {{receiver}}, I wanted to remind you about the pending action we discussed. Please let me know if I can assist.",
            ],
        },
        "reschedule_apology": {
            "subjects": ["Need to reschedule", "Apologies for the schedule change", "Change of meeting time"],
            "bodies": [
                "Hi {{receiver}}, something urgent came up and I need to reschedule our meeting. Could we find another time that works for you?",
                "Hello {{receiver}}, I’m sorry but I’ll have to move our meeting to a different time. Please let me know your availability.",
                "Hey {{receiver}}, apologies for the change—I need to postpone our call. What would be a convenient time for you?",
            ],
        },
    }


def generate_emails(
    people: List[Dict[str, str]],
    templates: Dict[str, Dict[str, List[str]]],
    num_emails: int = 100,
) -> List[Dict[str, object]]:
    
    """Generate a list of synthetic emails with embeddings."""
    model = SentenceTransformer("all-MiniLM-L6-v2")
    emails: List[Dict[str, object]] = []
    tone_options = ["polite", "formal", "casual", "urgent"]
    now = datetime.utcnow()
    for i in range(num_emails):
        intent = random.choice(list(templates.keys()))
        tmpl = templates[intent]
        sender = random.choice(people)
        receiver = random.choice(people)
        while receiver["person_id"] == sender["person_id"]:
            receiver = random.choice(people)
        subject_template = random.choice(tmpl["subjects"])
        body_template = random.choice(tmpl["bodies"])
        other_person = random.choice([p for p in people if p["person_id"] not in (sender["person_id"], receiver["person_id"])])
        replacements = {
            "{{receiver}}": receiver["name"],
            "{{other}}": other_person["name"],
            "{{field}}": receiver["role"],
            "{{company}}": random.choice(["ACME", "Globex", "Initech", "Hooli"]),
        }
        subject = subject_template
        body = body_template
        for placeholder, value in replacements.items():
            subject = subject.replace(placeholder, value)
            body = body.replace(placeholder, value)
        email_id = f"email_{i+1:03d}"
        thread_id = f"thread_{(i // 5) + 1:03d}"
        timestamp = now - timedelta(days=random.randint(0, 10), minutes=random.randint(0, 1440))
        embedding = model.encode(body).tolist()
        emails.append({
            "email_id": email_id,
            "thread_id": thread_id,
            "sender_id": sender["person_id"],
            "receiver_id": receiver["person_id"],
            "subject": subject,
            "body": body,
            "intent_type": intent,
            "tone": random.choice(tone_options),
            "timestamp": timestamp.isoformat() + "Z",
            "embedding": embedding,
        })
    return emails


def main() -> None:
    # The script resides in src/, so project_root is one level up.
    project_root = Path(__file__).resolve().parents[1]
    output_dir = project_root / "data"
    output_dir.mkdir(exist_ok=True)
    people = generate_people(25)
    templates = generate_email_templates()
    emails = generate_emails(people, templates, 100)
    people_path = output_dir / "fake_people.json"
    emails_path = output_dir / "fake_emails.json"
    with people_path.open("w", encoding="utf-8") as f:
        json.dump(people, f, indent=2, ensure_ascii=False)
    with emails_path.open("w", encoding="utf-8") as f:
        json.dump(emails, f, indent=2, ensure_ascii=False)
    print(f"Generated {len(people)} people → {people_path.relative_to(project_root)}")
    print(f"Generated {len(emails)} emails → {emails_path.relative_to(project_root)}")


if __name__ == "__main__":
    main()