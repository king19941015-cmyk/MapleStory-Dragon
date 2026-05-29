import tkinter as tk
import keyboard
import pygame
import os
import sys

# =========================
# 資源路徑（EXE支援）
# =========================
def resource_path(relative_path):

    try:
        base_path = sys._MEIPASS

    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(
        base_path,
        relative_path
    )

# =========================
# 初始化 pygame mixer
# =========================
try:

    pygame.mixer.init()

except:
    pass

# =========================
# 載入音效
# =========================
try:

    alert_sound = pygame.mixer.Sound(
        resource_path("alert.wav")
    )

except:

    alert_sound = None

# =========================
# 播放提示音
# =========================
def play_alert_sound():

    global alert_sound

    try:

        if alert_sound:

            # 防止疊音
            alert_sound.stop()

            alert_sound.play()

    except:
        pass

# =========================
# 設定
# =========================
TIMER1_DEFAULT = 90
TIMER2_DEFAULT = 30

HOTKEY1 = "f1"
HOTKEY2 = "f2"

TRANSPARENT_COLOR = "#FF00FF"

BG_PANEL = "#181818"

COLOR1 = "#00E5FF"
COLOR2 = "#BB86FC"

WARNING_COLOR = "#FF4444"

DEFAULT_ALPHA = 0.96

# =========================
# 主視窗
# =========================
root = tk.Tk()

root.title("Boss Timer")

# 無邊框
root.overrideredirect(True)

# 真透明背景
root.configure(bg=TRANSPARENT_COLOR)

root.wm_attributes(
    "-transparentcolor",
    TRANSPARENT_COLOR
)

# 永遠置頂
root.attributes("-topmost", True)

# 初始透明度
root.attributes("-alpha", DEFAULT_ALPHA)

# 視窗大小
root.geometry("620x300")

# =========================
# 狀態
# =========================
lock_hud = False
toolbar_visible = False

last_beep_1 = -1
last_beep_2 = -1

timer1_ready = True
timer2_ready = True

# 防止 after 疊加
timer1_after_id = None
timer2_after_id = None

# =========================
# 平滑拖曳
# =========================
def start_move(event):

    if lock_hud:
        return

    root.start_x = event.x_root
    root.start_y = event.y_root

    root.win_x = root.winfo_x()
    root.win_y = root.winfo_y()

def do_move(event):

    if lock_hud:
        return

    dx = event.x_root - root.start_x
    dy = event.y_root - root.start_y

    new_x = root.win_x + dx
    new_y = root.win_y + dy

    root.geometry(f"+{new_x}+{new_y}")

# =========================
# 主容器
# =========================
main_frame = tk.Frame(
    root,
    bg=TRANSPARENT_COLOR
)

main_frame.pack(
    expand=True,
    fill="both",
    padx=20,
    pady=20
)

# =========================
# 標題
# =========================
title = tk.Label(
    main_frame,
    text="BOSS TIMER",
    font=("Bahnschrift", 16, "bold"),
    fg="white",
    bg=TRANSPARENT_COLOR
)

title.pack(
    pady=(0, 18)
)

# =========================
# Timer區域
# =========================
timer_frame = tk.Frame(
    main_frame,
    bg=TRANSPARENT_COLOR
)

timer_frame.pack()

# =========================
# Timer Box
# =========================
def create_timer_box(parent, color, text):

    frame = tk.Frame(
        parent,
        bg=BG_PANEL,
        highlightthickness=2,
        highlightbackground=color,
        bd=0
    )

    label = tk.Label(
        frame,
        text=text,
        font=("Bahnschrift", 32, "bold"),
        fg=color,
        bg=BG_PANEL,
        padx=30,
        pady=20
    )

    label.pack(
        padx=2,
        pady=2
    )

    return frame, label

# =========================
# Timer1
# =========================
timer1_box, timer1_label = create_timer_box(
    timer_frame,
    COLOR1,
    "01:30"
)

timer1_box.grid(
    row=0,
    column=0,
    padx=14
)

# =========================
# Timer2
# =========================
timer2_box, timer2_label = create_timer_box(
    timer_frame,
    COLOR2,
    "00:30"
)

timer2_box.grid(
    row=0,
    column=1,
    padx=14
)

# =========================
# INFO
# =========================
info = tk.Label(
    main_frame,
    text=f"{HOTKEY1.upper()} = 90s        {HOTKEY2.upper()} = 30s",
    font=("Bahnschrift", 10),
    fg="#BBBBBB",
    bg=TRANSPARENT_COLOR
)

info.pack(
    pady=(18, 10)
)

# =========================
# Timer 狀態
# =========================
timer1_remain = TIMER1_DEFAULT
timer2_remain = TIMER2_DEFAULT

timer1_running = False
timer2_running = False

# =========================
# 更新顯示
# =========================
def update_label(label, remain, normal_color, timer_index):

    global last_beep_1
    global last_beep_2

    mins = remain // 60
    secs = remain % 60

    label.config(
        text=f"{mins:02}:{secs:02}"
    )

    # 剩10秒
    if 0 < remain <= 10:

        current = label.cget("fg")

        if current == WARNING_COLOR:

            label.config(
                fg="white"
            )

        else:

            label.config(
                fg=WARNING_COLOR
            )

        should_beep = False

        if timer_index == 1:

            if last_beep_1 != remain:

                last_beep_1 = remain
                should_beep = True

        else:

            if last_beep_2 != remain:

                last_beep_2 = remain
                should_beep = True

        if should_beep:

            play_alert_sound()

    else:

        label.config(
            fg=normal_color
        )

# =========================
# Timer1 更新
# =========================
def update_timer1():

    global timer1_remain
    global timer1_running
    global timer1_ready
    global timer1_after_id

    if not timer1_running:
        return

    update_label(
        timer1_label,
        timer1_remain,
        COLOR1,
        1
    )

    if timer1_remain > 0:

        timer1_remain -= 1

        timer1_after_id = root.after(
            1000,
            update_timer1
        )

    else:

        timer1_running = False
        timer1_ready = False

        timer1_after_id = None

        timer1_remain = TIMER1_DEFAULT

        try:
            alert_sound.stop()

        except:
            pass

        update_label(
            timer1_label,
            timer1_remain,
            COLOR1,
            1
        )

# =========================
# Timer2 更新
# =========================
def update_timer2():

    global timer2_remain
    global timer2_running
    global timer2_ready
    global timer2_after_id

    if not timer2_running:
        return

    update_label(
        timer2_label,
        timer2_remain,
        COLOR2,
        2
    )

    if timer2_remain > 0:

        timer2_remain -= 1

        timer2_after_id = root.after(
            1000,
            update_timer2
        )

    else:

        timer2_running = False
        timer2_ready = False

        timer2_after_id = None

        timer2_remain = TIMER2_DEFAULT

        try:
            alert_sound.stop()

        except:
            pass

        update_label(
            timer2_label,
            timer2_remain,
            COLOR2,
            2
        )

# =========================
# Timer1 控制
# =========================
def start_timer1():

    global timer1_running
    global timer1_remain
    global timer1_ready
    global last_beep_1
    global timer1_after_id

    # 倒數中 -> 重置
    if timer1_running:

        if timer1_after_id:

            root.after_cancel(
                timer1_after_id
            )

            timer1_after_id = None

        timer1_running = False

        timer1_remain = TIMER1_DEFAULT

        timer1_ready = False

        last_beep_1 = -1

        try:
            alert_sound.stop()

        except:
            pass

        update_label(
            timer1_label,
            timer1_remain,
            COLOR1,
            1
        )

        return

    # 重置後 -> 開始
    if not timer1_ready:

        timer1_ready = True

        timer1_running = True

        last_beep_1 = -1

        update_timer1()

        return

    # 初次開始
    timer1_running = True

    last_beep_1 = -1

    update_timer1()

# =========================
# Timer2 控制
# =========================
def start_timer2():

    global timer2_running
    global timer2_remain
    global timer2_ready
    global last_beep_2
    global timer2_after_id

    # 倒數中 -> 重置
    if timer2_running:

        if timer2_after_id:

            root.after_cancel(
                timer2_after_id
            )

            timer2_after_id = None

        timer2_running = False

        timer2_remain = TIMER2_DEFAULT

        timer2_ready = False

        last_beep_2 = -1

        try:
            alert_sound.stop()

        except:
            pass

        update_label(
            timer2_label,
            timer2_remain,
            COLOR2,
            2
        )

        return

    # 重置後 -> 開始
    if not timer2_ready:

        timer2_ready = True

        timer2_running = True

        last_beep_2 = -1

        update_timer2()

        return

    # 初次開始
    timer2_running = True

    last_beep_2 = -1

    update_timer2()

# =========================
# 註冊快捷鍵
# =========================
def register_hotkeys():

    keyboard.unhook_all()

    keyboard.add_hotkey(
        HOTKEY1,
        start_timer1
    )

    keyboard.add_hotkey(
        HOTKEY2,
        start_timer2
    )

register_hotkeys()

# =========================
# 修改快捷鍵
# =========================
def set_hotkey(timer_index):

    global HOTKEY1
    global HOTKEY2

    popup = tk.Toplevel(root)

    popup.overrideredirect(True)

    popup.configure(bg="#111111")

    popup.attributes("-topmost", True)

    popup.geometry("260x90+700+400")

    label = tk.Label(
        popup,
        text="Press any key...",
        font=("Bahnschrift", 13),
        fg="white",
        bg="#111111"
    )

    label.pack(expand=True)

    popup.update()

    keyboard.unhook_all()

    while True:

        event = keyboard.read_event(
            suppress=True
        )

        if event.event_type == keyboard.KEY_DOWN:

            key = event.name
            break

    if timer_index == 1:
        HOTKEY1 = key
    else:
        HOTKEY2 = key

    register_hotkeys()

    info.config(
        text=f"{HOTKEY1.upper()} = 90s        {HOTKEY2.upper()} = 30s"
    )

    popup.destroy()

# =========================
# 工具列
# =========================
toolbar = tk.Frame(
    main_frame,
    bg="#111111",
    highlightthickness=1,
    highlightbackground="#333333",
    bd=0
)

BTN_STYLE = {
    "font": ("Bahnschrift", 9),
    "fg": "white",
    "bg": "#111111",
    "activebackground": "#222222",
    "activeforeground": "white",
    "relief": "flat",
    "bd": 0,
    "padx": 12,
    "pady": 5
}

# KEY1
btn_key1 = tk.Button(
    toolbar,
    text="KEY1",
    command=lambda: set_hotkey(1),
    **BTN_STYLE
)

btn_key1.pack(
    side="left",
    padx=4,
    pady=4
)

# KEY2
btn_key2 = tk.Button(
    toolbar,
    text="KEY2",
    command=lambda: set_hotkey(2),
    **BTN_STYLE
)

btn_key2.pack(
    side="left",
    padx=4,
    pady=4
)

# LOCK / UNLOCK
def toggle_lock():

    global lock_hud

    lock_hud = not lock_hud

    if lock_hud:

        btn_lock.config(
            text="UNLOCK"
        )

    else:

        btn_lock.config(
            text="LOCK"
        )

btn_lock = tk.Button(
    toolbar,
    text="LOCK",
    command=toggle_lock,
    **BTN_STYLE
)

btn_lock.pack(
    side="left",
    padx=4,
    pady=4
)

# EXIT
def close_app(event=None):

    keyboard.unhook_all()

    root.destroy()

btn_close = tk.Button(
    toolbar,
    text="EXIT",
    command=close_app,
    **BTN_STYLE
)

btn_close.pack(
    side="left",
    padx=4,
    pady=4
)

# =========================
# 右鍵切換工具列
# =========================
def toggle_toolbar(event=None):

    global toolbar_visible

    toolbar_visible = not toolbar_visible

    if toolbar_visible:

        toolbar.pack(
            pady=(10, 0)
        )

    else:

        toolbar.pack_forget()

# =========================
# 拖曳綁定
# =========================
for widget in [
    root,
    title,
    timer_frame,
    timer1_box,
    timer2_box,
    timer1_label,
    timer2_label
]:

    widget.bind("<Button-1>", start_move)
    widget.bind("<B1-Motion>", do_move)

# =========================
# 右鍵呼叫工具列
# =========================
root.bind("<Button-3>", toggle_toolbar)

# =========================
# 滾輪調整透明度
# =========================
def mouse_wheel(event):

    current = root.attributes("-alpha")

    if event.delta > 0:
        current += 0.03
    else:
        current -= 0.03

    current = max(
        0.35,
        min(1.0, current)
    )

    root.attributes(
        "-alpha",
        current
    )

root.bind("<MouseWheel>", mouse_wheel)

# =========================
# ESC 關閉
# =========================
root.bind("<Escape>", close_app)

# =========================
# 啟動
# =========================
root.mainloop()