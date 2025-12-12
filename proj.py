import customtkinter as ctk
from tkinter import messagebox
import networkx as nx
import matplotlib.pyplot as plt

# ---------------- Deadlock Logic ----------------
class DeadlockDetector:
    def __init__(self):
        self.graph = {}

    def add_wait(self, p1, p2):
        if p1 not in self.graph: 
            self.graph[p1] = []
        self.graph[p1].append(p2)

    def delete_wait(self, p1, p2):
        self.graph[p1].remove(p2)
        if len(self.graph[p1]) == 0:
            del self.graph[p1]

    def clear_all(self):
        self.graph.clear()

    def detect_deadlock(self):
        visited = set()
        recursion = set()

        def dfs(proc):
            visited.add(proc)
            recursion.add(proc)
            for nxt in self.graph.get(proc, []):
                if nxt not in visited:
                    if dfs(nxt):
                        return True
                elif nxt in recursion:
                    return True
            recursion.remove(proc)
            return False

        for p in self.graph:
            if p not in visited:
                if dfs(p):
                    return True
        return False


detector = DeadlockDetector()

# ---------------- GUI ----------------
ctk.set_appearance_mode("light")        # light theme
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("Automated Deadlock Detection Tool")
app.geometry("950x600")

# Sidebar
sidebar = ctk.CTkFrame(app, width=200, corner_radius=0)
sidebar.pack(side="left", fill="y")

ctk.CTkLabel(sidebar, text="Navigation", font=("Segoe UI", 18, "bold")).pack(pady=20)

def show_dashboard():
    frame_graph.pack_forget()
    frame_dashboard.pack(fill="both", expand=True)

def show_graph():
    frame_dashboard.pack_forget()
    frame_graph.pack(fill="both", expand=True)
    draw_graph()

ctk.CTkButton(sidebar, text="Dashboard", command=show_dashboard, width=180).pack(pady=10)
ctk.CTkButton(sidebar, text="Graph View", command=show_graph, width=180).pack(pady=10)

# ---------------- Dashboard Frame ----------------
frame_dashboard = ctk.CTkFrame(app)
frame_dashboard.pack(fill="both", expand=True)

ctk.CTkLabel(frame_dashboard, text="Process Dependencies", font=("Segoe UI", 20, "bold")).pack(pady=20)

input_frame = ctk.CTkFrame(frame_dashboard)
input_frame.pack(pady=10)

entry_p1 = ctk.CTkEntry(input_frame, width=160, height=40, placeholder_text="P1 (Waiting)")
entry_p2 = ctk.CTkEntry(input_frame, width=160, height=40, placeholder_text="P2 (Being waited on)")
entry_p1.grid(row=0, column=0, padx=10, pady=8)
entry_p2.grid(row=0, column=1, padx=10, pady=8)

# Listbox replacement (textbox)
relation_box = ctk.CTkTextbox(frame_dashboard, width=520, height=250, font=("Consolas", 14))
relation_box.pack(pady=20)

# Action log
log_box = ctk.CTkTextbox(frame_dashboard, width=520, height=120, font=("Consolas", 12))
log_box.pack(pady=5)
log_box.insert("end", "Action Log:\n")

# Button actions
def add_relation():
    p1 = entry_p1.get().strip()
    p2 = entry_p2.get().strip()
    if not p1 or not p2:
        return messagebox.showwarning("Input Error", "Enter both process names")
    detector.add_wait(p1, p2)
    relation_box.insert("end", f"{p1} waits for {p2}\n")
    log_box.insert("end", f"Added relation: {p1} -> {p2}\n")

def delete_relation():
    lines = relation_box.get("1.0", "end").splitlines()
    if not lines:
        return
    last = lines[-1]
    if "waits for" not in last: return
    p1, p2 = last.split(" waits for ")
    detector.delete_wait(p1, p2)
    relation_box.delete("end-2l", "end-1l")
    log_box.insert("end", f"Deleted relation: {p1} -> {p2}\n")

def clear_all():
    detector.clear_all()
    relation_box.delete("1.0", "end")
    log_box.insert("end", "Cleared all relations\n")

def detect_deadlock():
    if detector.detect_deadlock():
        messagebox.showerror("Deadlock", " Deadlock Detected!")
        log_box.insert("end", "Deadlock detected\n")
    else:
        messagebox.showinfo("No Deadlock", " No Deadlock Found")
        log_box.insert("end", "No deadlock found\n")

ctk.CTkButton(frame_dashboard, text="Add", command=add_relation).pack(pady=5)
ctk.CTkButton(frame_dashboard, text="Delete Last", command=delete_relation).pack(pady=5)
ctk.CTkButton(frame_dashboard, text="Clear", command=clear_all).pack(pady=5)
ctk.CTkButton(frame_dashboard, text="Detect Deadlock", command=detect_deadlock, width=200, height=50).pack(pady=18)

# ---------------- Graph Frame ----------------
frame_graph = ctk.CTkFrame(app)

def draw_graph():
    G = nx.DiGraph()
    for p, waits in detector.graph.items():
        for w in waits:
            G.add_edge(p, w)

    plt.figure(figsize=(5, 4))
    nx.draw(G, with_labels=True, node_size=2500, node_color="#90caf9", arrowsize=18)
    plt.title("Wait-For Graph")
    plt.show()

app.mainloop()
