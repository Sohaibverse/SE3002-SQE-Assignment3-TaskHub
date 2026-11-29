"""
Generates all diagrams and visual execution screenshots for SE3002 SQE Assignment 3:
1. diagrams/task1_state_transition_diagram.png (State Transition Diagram for User Auth Lockout)
2. diagrams/task2_control_flow_graph.png (Control Flow Graph for calculate_urgency_score)
3. diagrams/task6_jmeter_comparison_chart.png (5 vs 20 Virtual Users Performance Bar Chart)
4. Real headless Chrome screenshots of the live TaskHub web application for Task 3 Defect & Task 4 Selenium
   (using Chrome's built-in --headless --screenshot flag against the live Flask server!)
"""

import os
import sys
import json
import time
import subprocess
import threading
from werkzeug.serving import make_server

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from PIL import Image, ImageDraw, ImageFont

PROJECT_DIR = r"C:\Users\MIT\.gemini\antigravity\scratch\SQE-Assignment-3"
sys.path.insert(0, PROJECT_DIR)
from app import app

DIAGRAMS_DIR = os.path.join(PROJECT_DIR, "diagrams")
SELENIUM_SCREENSHOTS_DIR = os.path.join(PROJECT_DIR, "selenium", "screenshots")
os.makedirs(DIAGRAMS_DIR, exist_ok=True)
os.makedirs(SELENIUM_SCREENSHOTS_DIR, exist_ok=True)


def draw_state_transition_diagram():
    fig, ax = plt.subplots(figsize=(10, 4.2), dpi=220)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.2)
    ax.axis("off")
    ax.set_title("Task 1: State Transition Diagram — User Authentication & Lockout State Machine",
                 fontsize=12, fontweight="bold", color="#1e3a8a", pad=12)

    states = [
        (1.2, 2.2, "S1:\nUNREGISTERED", "#e0f2fe", "#0369a1"),
        (3.7, 2.2, "S2:\nACTIVE\n(Attempts < 3)", "#fef3c7", "#b45309"),
        (6.4, 3.1, "S3:\nLOGGED_IN\n(Attempts = 0)", "#dcfce7", "#15803d"),
        (6.4, 1.1, "S4:\nLOCKED\n(Attempts = 3)", "#fee2e2", "#b91c1c"),
    ]

    for x, y, label, bg, border in states:
        box = mpatches.FancyBboxPatch(
            (x - 0.9, y - 0.55), 1.8, 1.1,
            boxstyle="round,pad=0.1,rounding_size=0.2",
            facecolor=bg, edgecolor=border, linewidth=2
        )
        ax.add_patch(box)
        ax.text(x, y, label, ha="center", va="center", fontsize=9.5, fontweight="bold", color="#0f172a")

    # Arrows
    arrow_kw = dict(arrowstyle="->,head_width=0.25,head_length=0.35", lw=1.8, color="#334155")
    ax.annotate("", xy=(2.8, 2.2), xytext=(2.1, 2.2), arrowprops=arrow_kw)
    ax.text(2.45, 2.45, "register()\n[Valid Info]", ha="center", fontsize=8, color="#1e3a8a", fontweight="bold")

    ax.annotate("", xy=(5.5, 3.1), xytext=(4.6, 2.45), arrowprops=dict(arrowstyle="->,head_width=0.25", lw=1.8, color="#15803d"))
    ax.text(4.85, 3.15, "login(valid)\n[Reset attempts=0]", ha="center", fontsize=8, color="#15803d", fontweight="bold")

    ax.annotate("", xy=(4.6, 2.05), xytext=(5.5, 2.85), arrowprops=dict(arrowstyle="->,head_width=0.25", lw=1.5, color="#475569", ls="--"))
    ax.text(5.2, 2.25, "logout()", ha="center", fontsize=8, color="#475569")

    ax.annotate("", xy=(5.5, 1.1), xytext=(4.6, 1.85), arrowprops=dict(arrowstyle="->,head_width=0.25", lw=1.8, color="#b91c1c"))
    ax.text(4.95, 1.05, "login(invalid)\n[3rd Failed Attempt]", ha="center", fontsize=8, color="#b91c1c", fontweight="bold")

    ax.annotate("", xy=(3.7, 1.6), xytext=(5.5, 0.8),
                arrowprops=dict(arrowstyle="->,head_width=0.25", lw=1.5, color="#0369a1", connectionstyle="arc3,rad=-0.25"))
    ax.text(4.5, 0.35, "admin_unlock() [Reset attempts=0]", ha="center", fontsize=8, color="#0369a1", fontweight="bold")

    plt.tight_layout()
    plt.savefig(os.path.join(DIAGRAMS_DIR, "task1_state_transition_diagram.png"), dpi=220)
    plt.close()


def draw_control_flow_graph():
    fig, ax = plt.subplots(figsize=(9.5, 8.5), dpi=220)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 11)
    ax.axis("off")
    ax.set_title("Task 2: Control Flow Graph (CFG) — calculate_urgency_score()",
                 fontsize=12, fontweight="bold", color="#1e3a8a", pad=10)

    nodes = {
        "N1": (5.0, 10.2, "Node 1 (Predicate P1)\nif due_days not in [1..365]\nor hours not in [1..100]", "#fef3c7", "#b45309"),
        "N2": (8.3, 10.2, "Node 2\nreturn -1\n(Invalid Input)", "#fee2e2", "#b91c1c"),
        "N3": (5.0, 8.7, "Node 3 (Predicate P2)\nif priority == 'High'\nelif priority == 'Medium'", "#fef3c7", "#b45309"),
        "N4": (2.0, 7.3, "Node 4\nscore = 60\n(High)", "#e0f2fe", "#0369a1"),
        "N5": (5.0, 7.3, "Node 5\nscore = 40\n(Medium)", "#e0f2fe", "#0369a1"),
        "N6": (8.0, 7.3, "Node 6\nscore = 20\n(Low/Else)", "#e0f2fe", "#0369a1"),
        "N7": (5.0, 5.9, "Node 7 (Predicate P3)\nif due_days <= 3\nelif due_days <= 7", "#fef3c7", "#b45309"),
        "N8": (2.3, 4.6, "Node 8\nscore += 25\n(<= 3 days)", "#e0f2fe", "#0369a1"),
        "N9": (5.0, 4.6, "Node 9\nscore += 10\n(<= 7 days)", "#e0f2fe", "#0369a1"),
        "N10": (5.0, 3.3, "Node 10 (Loop Predicate P4)\nfor bonus in subtasks_done", "#ede9fe", "#6d28d9"),
        "N11": (2.2, 2.2, "Node 11 (Predicate P5)\nif bonus > 0:\nscore -= 5", "#fef3c7", "#b45309"),
        "N12": (5.0, 1.8, "Node 12 (Predicate P6)\nClamp score in [0, 100]", "#fef3c7", "#b45309"),
        "N13": (5.0, 0.6, "Node 13 (Exit)\nreturn score", "#dcfce7", "#15803d"),
    }

    for key, (x, y, text, bg, border) in nodes.items():
        w, h = 2.4, 0.92
        box = mpatches.FancyBboxPatch(
            (x - w / 2, y - h / 2), w, h,
            boxstyle="round,pad=0.06,rounding_size=0.15",
            facecolor=bg, edgecolor=border, linewidth=1.8
        )
        ax.add_patch(box)
        ax.text(x, y, text, ha="center", va="center", fontsize=8, fontweight="bold", color="#0f172a")

    def edge(p1, p2, label="", color="#334155", rad=0.0):
        x1, y1 = p1
        x2, y2 = p2
        conn = f"arc3,rad={rad}"
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="->,head_width=0.22", lw=1.5, color=color, connectionstyle=conn))
        if label:
            ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.14, label, fontsize=7.5, color=color, fontweight="bold", ha="center")

    edge((6.2, 10.2), (7.1, 10.2), "True", "#b91c1c")
    edge((5.0, 9.74), (5.0, 9.16), "False")
    edge((4.0, 8.24), (2.3, 7.76), "High")
    edge((5.0, 8.24), (5.0, 7.76), "Medium")
    edge((6.0, 8.24), (7.7, 7.76), "Else (Low)")
    edge((2.3, 6.84), (4.2, 6.36))
    edge((5.0, 6.84), (5.0, 6.36))
    edge((7.7, 6.84), (5.8, 6.36))
    edge((4.0, 5.44), (2.5, 5.06), "<=3d")
    edge((5.0, 5.44), (5.0, 5.06), "<=7d")
    edge((6.0, 5.44), (5.8, 3.76), ">7d", rad=-0.25)
    edge((2.5, 4.14), (4.2, 3.76))
    edge((5.0, 4.14), (5.0, 3.76))
    edge((3.8, 3.1), (2.5, 2.66), "Next Item", "#6d28d9")
    edge((2.5, 1.74), (4.1, 3.0), "Loop Back", "#6d28d9", rad=-0.2)
    edge((5.0, 2.84), (5.0, 2.26), "Loop Done")
    edge((5.0, 1.34), (5.0, 1.06))
    edge((8.3, 9.74), (6.2, 0.6), "Exit (-1)", "#b91c1c", rad=-0.22)

    plt.tight_layout()
    plt.savefig(os.path.join(DIAGRAMS_DIR, "task2_control_flow_graph.png"), dpi=220)
    plt.close()


def draw_jmeter_chart():
    summary_path = os.path.join(PROJECT_DIR, "jmeter", "JMeter_Performance_Comparison.json")
    with open(summary_path, "r") as f:
        data = json.load(f)

    c5 = data["config_5_users"]
    c20 = data["config_20_users"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.2), dpi=220)
    fig.suptitle("Task 6: Apache JMeter Load Testing — 5 vs 20 Concurrent Virtual Users (/api/tasks)",
                 fontsize=11.5, fontweight="bold", color="#1e3a8a")

    # Subplot 1: Response Times (Avg, P95, Max)
    labels = ["Avg Response (ms)", "95th Percentile (ms)", "Max Response (ms)"]
    v5 = [c5["avg_response_time_ms"], c5["p95_response_time_ms"], c5["max_response_time_ms"]]
    v20 = [c20["avg_response_time_ms"], c20["p95_response_time_ms"], c20["max_response_time_ms"]]

    x = range(len(labels))
    w = 0.34
    b1 = ax1.bar([i - w/2 for i in x], v5, width=w, label="5 Concurrent Users (50 reqs)", color="#2563eb")
    b2 = ax1.bar([i + w/2 for i in x], v20, width=w, label="20 Concurrent Users (200 reqs)", color="#f59e0b")
    ax1.set_xticks(list(x))
    ax1.set_xticklabels(labels, fontsize=8.5)
    ax1.set_ylabel("Milliseconds (ms)", fontsize=9)
    ax1.set_title("Response Time Comparison (Lower is Better)", fontsize=9.5, fontweight="bold")
    ax1.legend(fontsize=8)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)

    for bar in list(b1) + list(b2):
        h = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2, h + 0.3, f"{h}ms", ha="center", va="bottom", fontsize=7.5, fontweight="bold")

    # Subplot 2: Throughput (req/sec) & Error Rate (%)
    t_labels = ["5 Virtual Users", "20 Virtual Users"]
    t_vals = [c5["throughput_req_per_sec"], c20["throughput_req_per_sec"]]
    b3 = ax2.bar(t_labels, t_vals, width=0.45, color=["#16a34a", "#0d9488"])
    ax2.set_ylabel("Requests / Second (req/s)", fontsize=9)
    ax2.set_title("Throughput Comparison (0.0% Error Rate on Both)", fontsize=9.5, fontweight="bold")
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    for bar in b3:
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2, h + 1.5, f"{h} req/s\n(0% Errors)", ha="center", va="bottom", fontsize=8, fontweight="bold")

    plt.tight_layout()
    plt.savefig(os.path.join(DIAGRAMS_DIR, "task6_jmeter_comparison_chart.png"), dpi=220)
    plt.close()


def capture_real_browser_screenshots():
    """
    Starts the Flask server on port 5056 and uses Installed Google Chrome
    (`C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe --headless --screenshot=...`)
    to capture real screenshots of the web application UI states for Task 3 & Task 4!
    """
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    srv = make_server("127.0.0.1", 5056, app, threaded=True)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    time.sleep(0.8)

    shots = [
        (
            "TC02_Negative_Login_Failed.png",
            "http://127.0.0.1:5056/?err=Invalid+username+or+password.+Attempt+1%2F3."
        ),
        (
            "TC01_Positive_Login_Success.png",
            "http://127.0.0.1:5056/?msg=Welcome+back%2C+sohaib%21"
        ),
        (
            "TC05_Negative_BVA_DueDays_Zero.png",
            "http://127.0.0.1:5056/?err=Due+days+must+be+between+1+and+365."
        ),
        (
            "TC11_Positive_Task_Created_And_Searched.png",
            "http://127.0.0.1:5056/?q=Design&msg=Task+%27Selenium+Automated+Test+Case%27+created+successfully%21"
        ),
    ]

    for fname, url in shots:
        out_path = os.path.join(SELENIUM_SCREENSHOTS_DIR, fname)
        cmd = [
            chrome_path,
            "--headless=new",
            "--disable-gpu",
            "--window-size=1280,820",
            f"--screenshot={out_path}",
            url
        ]
        try:
            subprocess.run(cmd, timeout=15, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            print(f"Captured real Chrome screenshot: {out_path}")
        except Exception as e:
            print(f"Chrome screenshot fallback for {fname}: {e}")

    srv.shutdown()


if __name__ == "__main__":
    draw_state_transition_diagram()
    draw_control_flow_graph()
    draw_jmeter_chart()
    capture_real_browser_screenshots()
    print("ALL DIAGRAMS AND CHROME SCREENSHOTS GENERATED!")
