"""Noor - Akbar ka apna PC assistant. Bilkul original code.
Ali (ladka awaaz) / Rabiya (ladki awaaz), gulabi gola, bol kar ya likh kar hukum.
"""
import json, os, re, subprocess, sys, threading, time, urllib.request, webbrowser
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, simpledialog

HOME = Path.home() / "NoorAssistant"
HOME.mkdir(exist_ok=True)
MEM_FILE = HOME / "memory.json"
KEY_FILE = HOME / "gemini_key.txt"

def load_mem():
    try: return json.loads(MEM_FILE.read_text(encoding="utf-8"))
    except Exception: return {"seekha": {}, "yaad": []}
def save_mem(m): MEM_FILE.write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")

URDU_MAP = {"ٹارچ":"torch","جلاؤ":"jalao","بند":"band","کھولو":"kholo","واٹس":"whatsapp",
 "ایپ":"app","یوٹیوب":"youtube","علی":"ali","ربیعہ":"rabiya","روکو":"ruko","وقت":"waqt",
 "پہیلی":"paheli","لطیفہ":"joke","کوڈنگ":"coding","ڈاؤن":"download","لوڈ":"load"}
def normalize(s):
    s = s.lower().strip()
    for k, v in URDU_MAP.items(): s = s.replace(k, v)
    s = re.sub(r"\b(zara|please|bhai|theek hai na|na)\b", " ", s)
    return re.sub(r"\s+", " ", s).strip()

PAHELIYAN = [("Woh kya hai jo chalti hai magar paon nahi?", "Ghadi!"),
             ("Woh kya hai jo sab ko dikhti hai magar pakdi nahi jati?", "Parchhai!")]
JOKES = ["Teacher: Homework kyun nahi kiya? Student: Sir, bijli gayi thi, andhere me neend aa gayi!",
         "Doctor: Aap ko araam ki sakht zaroorat hai. Mareez: To phir bill bhi araam se dunga!"]

class Noor:
    def __init__(self, root):
        self.root, self.persona, self.stopped = root, "Ali", False
        self.mem = load_mem()
        root.title("Noor - Akbar ka Assistant"); root.geometry("520x680")
        root.configure(bg="#fff0f5")
        self.canvas = tk.Canvas(root, width=300, height=300, bg="#fff0f5", highlightthickness=0)
        self.canvas.pack(pady=10)
        self.orb = self.canvas.create_oval(40, 40, 260, 260, fill="#ff69b4", outline="#ff1493", width=3)
        self.pulse = 0; self.animate_orb()
        self.status = tk.Label(root, text="Good morning, Boss Akbar", font=("Segoe UI", 16, "bold"),
                               bg="#fff0f5", fg="#c2185b"); self.status.pack()
        self.log = tk.Text(root, height=10, wrap="word", font=("Segoe UI", 11)); self.log.pack(fill="both", padx=12, pady=8)
        row = tk.Frame(root, bg="#fff0f5"); row.pack(fill="x", padx=12)
        self.entry = tk.Entry(row, font=("Segoe UI", 12)); self.entry.pack(side="left", fill="x", expand=True)
        self.entry.bind("<Return>", lambda e: self.from_text())
        tk.Button(row, text="BHEJO", command=self.from_text, bg="#ff69b4", fg="white").pack(side="left", padx=4)
        tk.Button(row, text="🎤 BOLO", command=self.listen, bg="#ba68c8", fg="white").pack(side="left")
        row2 = tk.Frame(root, bg="#fff0f5"); row2.pack(pady=8)
        tk.Button(row2, text="Ali", command=lambda: self.set_persona("Ali")).pack(side="left", padx=4)
        tk.Button(row2, text="Rabiya", command=lambda: self.set_persona("Rabiya")).pack(side="left", padx=4)
        tk.Button(row2, text="Gemini Key", command=self.set_key).pack(side="left", padx=4)
        tk.Button(row2, text="■ STOP", command=self.stop, bg="red", fg="white",
                  font=("Segoe UI", 12, "bold")).pack(side="left", padx=8)
        tk.Label(root, text="Created by Akbar", bg="#fff0f5", fg="#888").pack(side="bottom", pady=6)
        self.say("Assalam-o-Alaikum Boss Akbar, main Noor hun. Bol kar ya likh kar hukum dein.")

    def animate_orb(self):
        self.pulse = (self.pulse + 1) % 40
        r = 110 + (10 if self.pulse < 20 else 20 - self.pulse // 2)
        self.canvas.coords(self.orb, 150 - r, 150 - r, 150 + r, 150 + r)
        self.root.after(80, self.animate_orb)

    def say(self, text):
        self.status.config(text=f"{self.persona} bol raha hai..." if self.persona == "Ali" else f"{self.persona} bol rahi hai...")
        self.log.insert("end", f"{self.persona}: {text}\n"); self.log.see("end")
        threading.Thread(target=self._speak, args=(text,), daemon=True).start()
    def _speak(self, text):
        try:
            import pyttsx3
            eng = pyttsx3.init(); eng.setProperty("rate", 165)
            voices = eng.getProperty("voices")
            want_female = self.persona == "Rabiya"
            for v in voices:
                name = (v.name or "").lower()
                if want_female and any(w in name for w in ("zira", "female", "heera", "kalpana")):
                    eng.setProperty("voice", v.id); break
                if not want_female and any(w in name for w in ("david", "male", "ravi", "hemant")):
                    eng.setProperty("voice", v.id); break
            eng.say(text); eng.runAndWait()
        except Exception: pass

    def set_persona(self, name):
        self.persona = name
        self.canvas.itemconfig(self.orb, fill="#ff69b4" if name == "Rabiya" else "#64b5f6",
                               outline="#ff1493" if name == "Rabiya" else "#1976d2")
        self.say(f"Ji Boss, main {name} hun.")
    def stop(self):
        self.stopped = True; self.say("Ruk gaya Boss. Naya hukum dein.")
    def set_key(self):
        key = simpledialog.askstring("Gemini Key", "Apni Gemini key yahan dalo (sirf is PC par save hogi):", show="*")
        if key:
            KEY_FILE.write_text(key.strip(), encoding="utf-8")
            self.say("Key save ho gayi, sirf is PC par rahegi.")
    def confirm(self, what):
        return messagebox.askyesno("Ijazat", f"Boss, kya main {what}?")

    def from_text(self):
        cmd = self.entry.get().strip(); self.entry.delete(0, "end")
        if cmd: self.handle(cmd)
    def listen(self):
        self.status.config(text="LISTENING...")
        threading.Thread(target=self._listen, daemon=True).start()
    def _listen(self):
        try:
            import speech_recognition as sr
            r = sr.Recognizer()
            with sr.Microphone() as src:
                audio = r.listen(src, timeout=8, phrase_time_limit=10)
            text = r.recognize_google(audio, language="ur-PK")
            self.root.after(0, self.handle, text)
        except Exception:
            self.root.after(0, self.say, "Awaaz saaf nahi ayi Boss, likh kar hukum dein ya dobara bolen.")

    def open_app(self, name):
        urls = {"youtube": "https://www.youtube.com", "whatsapp": "https://web.whatsapp.com",
                "google": "https://www.google.com", "gmail": "https://mail.google.com",
                "facebook": "https://www.facebook.com", "instagram": "https://www.instagram.com"}
        apps = {"notepad": "notepad.exe", "calculator": "calc.exe", "paint": "mspaint.exe",
                "explorer": "explorer.exe", "capcut": "CapCut.exe"}
        if name in urls: webbrowser.open(urls[name]); return f"{name} khol diya Boss."
        if name in apps:
            try: subprocess.Popen(apps[name]); return f"{name} khol diya Boss."
            except Exception: return f"{name} is PC par nahi mila Boss."
        return None

    def screenshot_info(self):
        try:
            from PIL import ImageGrab
            img = ImageGrab.grab()
            path = HOME / f"screen-{int(time.time())}.png"; img.save(path)
            return f"Screen ki tasveer le li Boss, size {img.width}x{img.height}, file: {path}"
        except Exception:
            return "Screen ki tasveer ke liye Pillow chahiye Boss, abhi nahi mil saka."

    def gemini_ask(self, question):
        if not KEY_FILE.exists(): return None
        try:
            key = KEY_FILE.read_text(encoding="utf-8").strip()
            body = json.dumps({"contents": [{"parts": [{"text":
                f"Tum Noor ho, Akbar ke assistant. Roman Urdu me chhota saaf jawab do: {question}"}]}]}).encode()
            req = urllib.request.Request(
                f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={key}",
                data=body, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read())
            return data["candidates"][0]["content"]["parts"][0]["text"].strip()
        except Exception: return None

    def handle(self, raw):
        self.stopped = False
        self.log.insert("end", f"Akbar: {raw}\n"); self.log.see("end")
        s = normalize(raw)
        # Seekha hua hukum
        for phrase, action in self.mem.get("seekha", {}).items():
            if phrase in s: return self.handle(action)
        if s.startswith(("seekho", "yaad rakho")):
            m = re.search(r"(?:seekho|yaad rakho)\s+(.+?)\s*=\s*(.+)", s)
            if m:
                self.mem["seekha"][m.group(1).strip()] = m.group(2).strip(); save_mem(self.mem)
                return self.say("Seekh liya Boss, yaad rakhunga.")
            self.mem["yaad"].append(raw); save_mem(self.mem)
            return self.say("Yaad kar liya Boss.")
        if "ruko" in s or s == "stop": return self.stop()
        if "rabiya" in s and ("bulao" in s or "awaaz" in s): return self.set_persona("Rabiya")
        if "ali" in s and ("bulao" in s or "awaaz" in s): return self.set_persona("Ali")
        if "paheli" in s:
            q, a = PAHELIYAN[int(time.time()) % len(PAHELIYAN)]
            return self.say(f"Paheli suno Boss: {q} ... Jawab: {a}")
        if "joke" in s or "latifa" in s:
            return self.say(JOKES[int(time.time()) % len(JOKES)])
        if "waqt" in s or "time" in s:
            return self.say("Boss, abhi waqt hai " + time.strftime("%I:%M %p, %d %B %Y"))
        if "screen" in s and ("dekho" in s or "tasveer" in s or "screenshot" in s):
            return self.say(self.screenshot_info())
        if "coding" in s or "code" in s:
            webbrowser.open("https://www.programiz.com/python-programming/online-compiler/")
            return self.say("Coding wali jagah khol di Boss. Batao kya banana hai — app, website ya game?")
        if "download" in s:
            url = re.search(r"https?://\S+", raw)
            if url and self.confirm(f"ye file download karun?\n{url.group(0)}"):
                threading.Thread(target=self._download, args=(url.group(0),), daemon=True).start()
                return self.say("Download shuru kar diya Boss.")
            return self.say("Download ke liye link dein Boss, ijazat ke baghair kuch nahi utarunga.")
        if any(w in s for w in ("shutdown", "band karo pc", "restart")):
            if self.confirm("PC band/restart karun?"):
                subprocess.Popen(["shutdown", "/s", "/t", "10"])
                return self.say("PC 10 second me band hoga Boss.")
            return self.say("Theek hai Boss, nahi karta.")
        for name in ("youtube", "whatsapp", "google", "gmail", "facebook", "instagram",
                     "notepad", "calculator", "paint", "explorer", "capcut"):
            if name in s:
                r = self.open_app(name)
                if r: return self.say(r)
        if "salam" in s or "assalam" in s:
            return self.say("Wa Alaikum Assalam Boss Akbar! Kaise hain aap?")
        # Gemini dimagh (key ho to)
        ans = self.gemini_ask(raw)
        if ans: return self.say(ans)
        self.say("Samajh nahi aya Boss. Aise bolo: 'YouTube kholo', 'paheli sunao', 'waqt batao', ya Gemini key dalo to har sawal ka jawab dunga.")

    def _download(self, url):
        try:
            dest = HOME / url.rstrip("/").split("/")[-1]
            urllib.request.urlretrieve(url, dest)
            self.root.after(0, self.say, f"Download ho gaya Boss: {dest}")
        except Exception as e:
            self.root.after(0, self.say, f"Download nahi hua Boss: {e}")

if __name__ == "__main__":
    root = tk.Tk(); Noor(root); root.mainloop()
