import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk
import easyocr
import cv2
import numpy as np
import time
from threading import Thread

reader = easyocr.Reader(['en'])
root = tk.Tk()
root.title("Python Code Inspection System")
root.geometry("1200x700")

last10_results = []
good_count = 0
bad_count = 0

training_lines_set1 = [
    "REM120010",
    "07/2020",
    "10/2022",
    "5400.00"
]

training_lines_set2 = [
    "N2840016",
    "03/2024",
    "02/2026",
    "180.00"
]

training_lines_set3 = [
    "P5CCS24002",
    "DEC. 2024",
    "MAR. 2027",
    "206.30"
]

current_training_lines = training_lines_set1

def set_training_lines(set_name):
    global current_training_lines
    if set_name == "set1":
        current_training_lines = training_lines_set1
    elif set_name == "set2":
        current_training_lines = training_lines_set2
    elif set_name == "set3":
        current_training_lines = training_lines_set3

top_frame = tk.Frame(root, bd=2, relief="groove", padx=5, pady=5, bg="#e0e0e0")
top_frame.pack(side=tk.TOP, fill=tk.X)

tk.Label(top_frame, text="Camera Status:", bg="#e0e0e0", font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=5)
tk.Button(top_frame, text="Start", bg="green", fg="white").pack(side=tk.LEFT)
tk.Button(top_frame, text="Stop", bg="red", fg="white").pack(side=tk.LEFT)


camera_running = False
cap = None
latest_frame = None  
previous_lines_cache = None

def start_camera():
    global camera_running, cap, latest_frame
    if camera_running:
        return
    camera_running = True
    latest_frame = None
    cap = cv2.VideoCapture(0)
    update_camera_preview()

def stop_camera():
    global camera_running, cap, latest_frame
    camera_running = False
    latest_frame = None
    if cap is not None:
        cap.release()
        cap = None

def update_camera_preview():
    global cap, camera_running, latest_frame
    if not camera_running or cap is None:
        return
    ret, frame = cap.read()
    if ret:
        latest_frame = frame.copy()
        img_disp = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img_pil = Image.fromarray(img_disp)
        img_pil.thumbnail((500, 500))
        img_tk = ImageTk.PhotoImage(img_pil)
        image_label.config(image=img_tk)
        image_label.image = img_tk
    root.after(15, update_camera_preview) 

def lines_different(new_lines, old_lines):
    if old_lines is None:
        return True
    if len(new_lines) != len(old_lines):
        return True
    for nl, ol in zip(new_lines, old_lines):
        if nl.strip() != ol.strip():
            return True
    return False

def ocr_verify_from_camera():
    if latest_frame is not None:
        process_frame_with_ocr(latest_frame)

tk.Button(top_frame, text="Start Camera", command=start_camera).pack(side=tk.LEFT, padx=5)
tk.Button(top_frame, text="Stop Camera", command=stop_camera).pack(side=tk.LEFT, padx=5)
tk.Button(top_frame, text="Verify", command=lambda: Thread(target=ocr_verify_from_camera).start()).pack(side=tk.LEFT, padx=5)

tk.Label(top_frame, text="Trigger Mode: Auto", bg="#e0e0e0").pack(side=tk.LEFT, padx=10)
tk.Label(top_frame, text="Serial No: 2025MIDORI001", bg="#e0e0e0").pack(side=tk.LEFT, padx=10)
tk.Label(top_frame, text="User: admin", bg="#e0e0e0").pack(side=tk.LEFT, padx=10)
tk.Button(top_frame, text="Dashboard").pack(side=tk.RIGHT, padx=5)
tk.Button(top_frame, text="Logout").pack(side=tk.RIGHT, padx=5)
tk.Label(top_frame, text="MiDORi", bg="#e0e0e0", font=("Arial", 12, "bold"), fg="green").pack(side=tk.RIGHT, padx=10)


left_frame = tk.Frame(root, bd=2, relief="groove", padx=5, pady=5)
left_frame.pack(side=tk.LEFT, fill=tk.Y)

tk.Label(left_frame, text="Mode", font=("Arial", 12, "bold")).pack(anchor="w")
mode_var = tk.StringVar(value="detection")
tk.Radiobutton(left_frame, text="Detection Only", variable=mode_var, value="detection").pack(anchor="w")
tk.Radiobutton(left_frame, text="Detection + Recognition", variable=mode_var, value="recognition").pack(anchor="w")

tk.Label(left_frame, text="Training Set", font=("Arial", 10, "bold")).pack(anchor="w", pady=5)
training_set_var = tk.StringVar(value="set1")
tk.Radiobutton(left_frame, text="Set 1 (REM120010)", variable=training_set_var, value="set1",
               command=lambda: set_training_lines("set1")).pack(anchor="w")
tk.Radiobutton(left_frame, text="Set 2 (N2840016)", variable=training_set_var, value="set2",
               command=lambda: set_training_lines("set2")).pack(anchor="w")
tk.Radiobutton(left_frame, text="Set 3 (P5CCS24002)", variable=training_set_var, value="set3",
               command=lambda: set_training_lines("set3")).pack(anchor="w")

tk.Label(left_frame, text="Line Info", font=("Arial", 10, "bold")).pack(anchor="w", pady=5)
line_count_label = tk.Label(left_frame, text="No. of Lines: 0", font=("Arial", 10))
line_count_label.pack(anchor="w")

line_display_area = tk.Frame(left_frame)
line_display_area.pack(fill="both", expand=True, pady=(5,0))

line_canvas = tk.Canvas(line_display_area, height=300)
line_scrollbar = tk.Scrollbar(line_display_area, orient="vertical", command=line_canvas.yview)
line_scrollbar.pack(side="right", fill="y")
line_canvas.pack(side="left", fill="both", expand=True)
line_container = tk.Frame(line_canvas)
line_canvas.create_window((0, 0), window=line_container, anchor="nw")
line_canvas.configure(yscrollcommand=line_scrollbar.set)
line_entries = []

upload_btn = tk.Button(left_frame, text="Upload Image")

center_frame = tk.Frame(root, bd=2, relief="groove")
center_frame.pack(side=tk.LEFT, expand=True)

image_label = tk.Label(center_frame)
image_label.pack()

right_frame = tk.Frame(root, bd=2, relief="groove", padx=5, pady=5)
right_frame.pack(side=tk.RIGHT, fill=tk.Y)

tk.Label(right_frame, text="Detection Result", font=("Arial", 12, "bold")).pack(anchor="w")
result_label = tk.Label(right_frame, text="N/A", font=("Arial", 14, "bold"), fg="blue")
result_label.pack(anchor="w", pady=5)
def_time_label = tk.Label(right_frame, text="Deflection Time: 0.00")
def_time_label.pack(anchor="w")
tk.Label(right_frame, text="Last 10 Results").pack(anchor="w", pady=5)
last10_label = tk.Label(right_frame, text="(None)")
last10_label.pack(anchor="w")
count_label = tk.Label(right_frame, text="Good: 0  Not Good: 0  Total: 0")
count_label.pack(anchor="w", pady=5)

def group_by_yx(results, y_thresh=20, x_merge_threshold=10):
    results = sorted(results, key=lambda r: (np.mean([p[1] for p in r[0]]), min(p[0] for p in r[0])))
    lines = []
    current_line_parts = []
    current_y = None
    for bbox, text, _ in results:
        y_center = np.mean([p[1] for p in bbox])
        x_left = min(p[0] for p in bbox)
        x_right = max(p[0] for p in bbox)
        if current_y is None or abs(y_center - current_y) < y_thresh:
            current_line_parts.append((x_left, x_right, text))
            current_y = y_center
        else:
            current_line_parts.sort(key=lambda p: p[0])
            processed_line_text = ""
            if current_line_parts:
                processed_line_text = current_line_parts[0][2]
                for i in range(1, len(current_line_parts)):
                    prev_x_right = current_line_parts[i-1][1]
                    curr_x_left = current_line_parts[i][0]
                    curr_text = current_line_parts[i][2]
                    if (curr_x_left - prev_x_right < x_merge_threshold) or \
                       (processed_line_text.endswith('.') and curr_text.strip().isdigit()) or \
                       (curr_text.startswith('.') and processed_line_text.strip().isdigit()) or \
                       (processed_line_text.endswith(',') and curr_text.strip().isdigit()):
                        processed_line_text += curr_text
                    else:
                        processed_line_text += " " + curr_text
            lines.append(processed_line_text.strip())
            current_y = y_center
            current_line_parts = [(x_left, x_right, text)]
    if current_line_parts:
        current_line_parts.sort(key=lambda p: p[0])
        processed_line_text = ""
        if current_line_parts:
            processed_line_text = current_line_parts[0][2]
            for i in range(1, len(current_line_parts)):
                prev_x_right = current_line_parts[i-1][1]
                curr_x_left = current_line_parts[i][0]
                curr_text = current_line_parts[i][2]
                if (curr_x_left - prev_x_right < x_merge_threshold) or \
                   (processed_line_text.endswith('.') and curr_text.strip().isdigit()) or \
                   (curr_text.startswith('.') and processed_line_text.strip().isdigit()) or \
                   (processed_line_text.endswith(',') and curr_text.strip().isdigit()):
                    processed_line_text += curr_text
                else:
                    processed_line_text += " " + curr_text
        lines.append(processed_line_text.strip())
    return lines

def process_frame_with_ocr(img_cv):
    global good_count, bad_count, last10_results, current_training_lines
    start_time = time.time()
    results = reader.readtext(img_cv)
    lines = group_by_yx(results)
    char_replacements = {
        'l': '1', 'L': '1', 'I': '1',
        'Z': '2',
        'S': '5',
        'O': '0'
    }
    for i in range(len(lines)):
        temp_line = lines[i]
        for old_char, new_char in char_replacements.items():
            temp_line = temp_line.replace(old_char, new_char)
        lines[i] = temp_line.strip()

        if current_training_lines == training_lines_set3 and i == 0 and "P5" in lines[0].upper():
            if "C" in current_training_lines[0].upper() and "0" in lines[0].upper() and \
               lines[0].upper().replace('0', 'C') == current_training_lines[0].upper():
                lines[0] = lines[0].upper().replace('0', 'C')
            elif "0" in current_training_lines[0].upper() and "C" in lines[0].upper() and \
                 lines[0].upper().replace('C', '0') == current_training_lines[0].upper():
                lines[0] = lines[0].upper().replace('C', '0')

        if (i == 1 or i == 2):
            if len(lines[i]) == 7 and lines[i][2] == '/' and lines[i][0:2].isdigit() and lines[i][3:].isdigit():
                pass
            elif len(lines[i]) == 7 and lines[i][2] == '1' and lines[i][0:2].isdigit() and lines[i][3:].isdigit():
                lines[i] = f"{lines[i][0:2]}/{lines[i][3:]}"
            elif ' ' in lines[i] and len(lines[i].replace(' ', '')) == 6:
                parts = lines[i].split(' ')
                if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
                    lines[i] = f"{parts[0]}/{parts[1]}"
            elif (lines[i].upper().startswith("DEC") or lines[i].upper().startswith("MAR")):
                parts = lines[i].replace('.', ' ').split()
                if len(parts) == 2 and parts[1].isdigit() and len(parts[1]) == 4:
                    lines[i] = f"{parts[0].upper()}. {parts[1]}"

        if lines[i].count(',') == 1 and lines[i].replace(',', '').replace('.', '').isdigit():
            lines[i] = lines[i].replace(',', '.')

    for ent_frame in line_container.winfo_children():
        ent_frame.destroy()
    line_entries.clear()

    img_display = img_cv.copy()
    for (bbox, _, _) in results:
        pts = [tuple(map(int, point)) for point in bbox]
        cv2.polylines(img_display, [np.array(pts)], isClosed=True, color=(0,255,0), thickness=2)

    img_display = cv2.cvtColor(img_display, cv2.COLOR_BGR2RGB)
    img_pil = Image.fromarray(img_display)
    img_pil.thumbnail((500, 500))
    img_tk = ImageTk.PhotoImage(img_pil)
    image_label.config(image=img_tk)
    image_label.image = img_tk

    line_count_label.config(text=f"No. of Lines: {len(lines)}")

    for i, text in enumerate(lines):
        f = tk.Frame(line_container)
        f.pack(anchor="w", pady=1, fill="x")
        tk.Label(f, text=f"Line {i+1}:").pack(side="left")
        e = tk.Entry(f, width=30)
        e.insert(0, text)
        e.pack(side="left", padx=2)
        line_entries.append(e)

    line_container.update_idletasks()
    line_canvas.config(scrollregion=line_canvas.bbox("all"))

    def_time = round(time.time() - start_time, 2)
    def_time_label.config(text=f"Deflection Time: {def_time}")

    match = True
    for i in range(len(current_training_lines)):
        if i >= len(lines):
            match = False
            break
        ocr_text = lines[i].strip().upper()
        expected_text = current_training_lines[i].strip().upper()
        if ocr_text != expected_text:
            match = False
            break

    if match:
        result_label.config(text="GOOD", fg="green")
        good_count += 1
        last10_results.append("🟢")
    else:
        result_label.config(text="NOT GOOD", fg="red")
        bad_count += 1
        last10_results.append("🔴")

    if len(last10_results) > 10:
        last10_results.pop(0)

    last10_label.config(text=" ".join(last10_results))
    count_label.config(text=f"Good: {good_count}  Not Good: {bad_count}  Total: {good_count + bad_count}")

def upload_image():
    file_path = filedialog.askopenfilename(
        title="Select Image", filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp")]
    )
    if file_path:
        img_cv = cv2.imread(file_path)
        if img_cv is None:
            return
        process_frame_with_ocr(img_cv)

upload_btn.config(command=upload_image)
upload_btn.pack(anchor="w", pady=10)

def on_closing():
    stop_camera()
    root.destroy()

root.protocol("WM_DELETE_WINDOW", on_closing)
root.mainloop()
