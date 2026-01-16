import tkinter as tk
from tkinter import ttk
import re
import firebase_admin
from firebase_admin import credentials, firestore
from datetime import datetime

# ---------------- Firebase Init ---------------- #
cred = credentials.Certificate("serviceAccountKey.json")
firebase_admin.initialize_app(cred)
db = firestore.client()

# ---------------- Common Passwords ---------------- #
common_passwords = [
    "password", "pass", "admin", "1234",
    "welcome", "login", "abc"
]

# ---------------- Password Analyzer ---------------- #
def analyze_password(password):
    score = 0
    tips = []

    if not password:
        return 0, "Weak ❌", "red", ["• Password cannot be empty"]

    lower_pass = password.lower()

    for word in common_passwords:
        if word in lower_pass:
            return 20, "Weak ❌", "red", [
                "• Avoid common passwords",
                "• Use uppercase, lowercase, number & symbol",
                "• Minimum 8 characters"
            ]

    rules = [
        (r".{8,}", 20, "• Use at least 8 characters"),
        (r"[A-Z]", 20, "• Add an uppercase letter"),
        (r"[a-z]", 20, "• Add a lowercase letter"),
        (r"[0-9]", 20, "• Include a number"),
        (r"[!@#$%^&*(),.?\":{}|<>]", 20, "• Use a special character")
    ]

    for pattern, points, tip in rules:
        if re.search(pattern, password):
            score += points
        else:
            tips.append(tip)

    if score <= 40:
        level, color = "Weak ❌", "red"
    elif score <= 60:
        level, color = "Moderate ⚠️", "orange"
    elif score <= 80:
        level, color = "Strong ✅", "blue"
    else:
        level, color = "Very Strong 🔥", "green"

    return score, level, color, tips

# ---------------- Save to Firebase ---------------- #
def save_to_firebase(score, level):
    db.collection("password_analysis").add({
        "strength_score": score,
        "strength_level": level,
        "timestamp": datetime.now()
    })

# ---------------- GUI Logic ---------------- #
def check_strength(event=None):
    password = password_entry.get()
    score, level, color, tips = analyze_password(password)

    strength_label.config(text=f"Strength: {level}", fg=color)
    progress['value'] = score
    score_label.config(text=f"Score: {score}/100")

    tips_box.config(state="normal")
    tips_box.delete("1.0", tk.END)

    if tips:
        for tip in tips:
            tips_box.insert(tk.END, tip + "\n")
    else:
        tips_box.insert(tk.END, "✔ Excellent! Your password is secure.")

    tips_box.config(state="disabled")

    # Save result to Firebase (NOT password)
    save_to_firebase(score, level)

def toggle_password():
    if password_entry.cget("show") == "":
        password_entry.config(show="*")
        toggle_btn.config(text="👁 Show")
    else:
        password_entry.config(show="")
        toggle_btn.config(text="🙈 Hide")

# ---------------- GUI Window ---------------- #
root = tk.Tk()
root.title("Key Guard - Password Strength Analyzer")
root.geometry("440x460")
root.resizable(False, False)

style = ttk.Style()
style.theme_use("clam")
style.configure("TProgressbar", thickness=20)

tk.Label(root, text="🔐 Key Guard", font=("Arial", 18, "bold")).pack(pady=5)
tk.Label(root, text="Enter Password:").pack()

frame = tk.Frame(root)
frame.pack(pady=5)

password_entry = tk.Entry(frame, show="*", width=25, font=("Arial", 12))
password_entry.pack(side="left", padx=5)
password_entry.bind("<KeyRelease>", check_strength)

toggle_btn = tk.Button(frame, text="👁 Show", command=toggle_password)
toggle_btn.pack(side="left")

strength_label = tk.Label(root, text="Strength: ", font=("Arial", 12, "bold"))
strength_label.pack(pady=10)

progress = ttk.Progressbar(root, length=320, maximum=100)
progress.pack()

score_label = tk.Label(root, text="Score: 0/100")
score_label.pack(pady=5)

tk.Label(root, text="Suggestions:", font=("Arial", 11, "bold")).pack(pady=5)

tips_box = tk.Text(root, height=6, width=48, state="disabled")
tips_box.pack(pady=5)

root.mainloop()
