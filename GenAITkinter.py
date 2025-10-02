import tkinter as tk
from tkinter import scrolledtext
import requests
import json
import os
from dotenv import load_dotenv

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
MEMORY_FILE = "memory.txt"
conversation_history = []

def save_memory_to_file(filename=MEMORY_FILE):
    
    with open(filename, "w", encoding="utf-8") as f:
        for role, message in conversation_history:
            f.write(f"{role}:{message}\n")

def load_memory_from_file(filename=MEMORY_FILE):
    if not os.path.exists(filename):
        return
    with open(filename, "r", encoding="utf-8") as f:
        for line in f:
            if ":" in line:
                role, message = line.strip().split(":", 1)
                if role in ["user", "model"]:
                    conversation_history.append((role, message))

def clear_memory():
    conversation_history.clear()
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        f.write("")
    chat_log.config(state='normal')
    chat_log.insert(tk.END, "Memory cleared.\n\n")
    chat_log.config(state='disabled')


def send_to_gemini(text):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_API_KEY}"
    headers = {
        "Content-Type": "application/json"
    }

    contents = []
    for role, message in conversation_history:
        contents.append({"role": role, "parts": [{"text": message}]})
    contents.append({"role": "user", "parts": [{"text": text}]})

    data = {"contents": contents}

    response = requests.post(url, headers=headers, data=json.dumps(data))
    if response.status_code == 200:
        try:
            content = response.json()
            reply = content['candidates'][0]['content']['parts'][0]['text']
            return reply
        except Exception as e:
            return f"Error parsing response: {e}"
    else:
        return f"API call failed ({response.status_code}): {response.text}"

def on_send():
    user_input = input_entry.get().strip()
    if not user_input:
        return

    chat_log.config(state='normal')
    chat_log.insert(tk.END, f"You: {user_input}\n")
    chat_log.see(tk.END)

    reply = send_to_gemini(user_input)

    chat_log.insert(tk.END, f"Chatbotku: {reply}\n\n")
    chat_log.config(state='disabled')

    conversation_history.append(("user", user_input))
    conversation_history.append(("model", reply))
    save_memory_to_file()

    input_entry.delete(0, tk.END)


root = tk.Tk()
root.title("Chatbot with Memory")

chat_log = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=80, height=20, state='disabled')
chat_log.pack(padx=10, pady=10)

input_frame = tk.Frame(root)
input_frame.pack(padx=10, pady=5)

input_entry = tk.Entry(input_frame, width=70)
input_entry.pack(side=tk.LEFT, padx=(0, 10))
input_entry.bind("<Return>", lambda event: on_send())

send_button = tk.Button(input_frame, text="Send", command=on_send)
send_button.pack(side=tk.LEFT)

clear_button = tk.Button(input_frame, text="Clear Memory", command=clear_memory)
clear_button.pack(side=tk.LEFT, padx=(10, 0))

load_memory_from_file()


root.mainloop()
