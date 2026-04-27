# ==============================================
# Smart Task Manager（GUI 版）
# 改良：年月日時間 全部用選擇方式（最直覺）
# 到時間會自動跳出提醒
# ==============================================

import tkinter as tk
from tkinter import messagebox
import json
import datetime


# =========================
# 檔案名稱
# =========================
FILE_NAME = "tasks.json"


# =========================
# 載入 / 儲存任務
# =========================

def load_tasks():
    try:
        with open(FILE_NAME, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return []


def save_tasks(tasks):
    with open(FILE_NAME, "w", encoding="utf-8") as file:
        json.dump(tasks, file, ensure_ascii=False, indent=4)


# =========================
# 格式化任務顯示
# =========================

def format_task(task):
    deadline = task.get("deadline", "")
    status = "已完成" if task.get("done") else "未完成"
    return f"{task['task']} | 截止：{deadline} | {status}"


# =========================
# 更新清單
# =========================

def refresh_listbox():
    listbox.delete(0, tk.END)
    tasks = load_tasks()

    for task in tasks:
        listbox.insert(tk.END, format_task(task))


# =========================
# 取得截止時間（年月日時間）
# =========================

def get_deadline_datetime():
    try:
        year = int(year_spinbox.get())
        month = int(month_spinbox.get())
        day = int(day_spinbox.get())
        hour = int(hour_spinbox.get())
        minute = int(minute_spinbox.get())

        deadline = datetime.datetime(
            year=year,
            month=month,
            day=day,
            hour=hour,
            minute=minute
        )

        return deadline

    except ValueError:
        return None


# =========================
# 新增任務
# =========================

def add_task():
    task_text = task_entry.get().strip()

    if not task_text:
        messagebox.showwarning("提醒", "請輸入任務內容")
        return

    deadline_dt = get_deadline_datetime()

    if deadline_dt is None:
        messagebox.showerror("錯誤", "時間輸入錯誤")
        return

    now = datetime.datetime.now()

    tasks = load_tasks()

    tasks.append({
        "task": task_text,
        "time": now.strftime("%Y-%m-%d %H:%M"),
        "deadline": deadline_dt.strftime("%Y-%m-%d %H:%M"),
        "done": False,
        "notified": False
    })

    save_tasks(tasks)

    task_entry.delete(0, tk.END)

    refresh_listbox()

    messagebox.showinfo("完成", "任務已新增")


# =========================
# 刪除任務
# =========================

def delete_task():
    selected = listbox.curselection()

    if not selected:
        messagebox.showwarning("提醒", "請先選擇任務")
        return

    index = selected[0]

    tasks = load_tasks()

    removed = tasks.pop(index)

    save_tasks(tasks)

    refresh_listbox()

    messagebox.showinfo("完成", f"已刪除：{removed['task']}")


# =========================
# 標記完成
# =========================

def mark_done():
    selected = listbox.curselection()

    if not selected:
        messagebox.showwarning("提醒", "請先選擇任務")
        return

    index = selected[0]

    tasks = load_tasks()

    tasks[index]["done"] = True
    tasks[index]["notified"] = True

    save_tasks(tasks)

    refresh_listbox()


# =========================
# 檢查截止時間
# =========================

def check_deadlines():
    tasks = load_tasks()

    now = datetime.datetime.now()

    changed = False

    for task in tasks:
        if task.get("done"):
            continue

        if task.get("notified"):
            continue

        deadline_text = task.get("deadline")

        try:
            deadline_dt = datetime.datetime.strptime(
                deadline_text,
                "%Y-%m-%d %H:%M"
            )

        except Exception:
            continue

        if now >= deadline_dt:
            messagebox.showwarning(
                "時間到提醒",
                f"任務：{task['task']}\n時間已到！"
            )

            task["notified"] = True

            changed = True

    if changed:
        save_tasks(tasks)

    window.after(300, check_deadlines)


# =========================
# 時鐘
# =========================

def update_clock():
    now = datetime.datetime.now()

    clock_label.config(
        text="現在時間：" + now.strftime("%Y-%m-%d %H:%M:%S")
    )

    window.after(1000, update_clock)


# =========================
# 建立 UI
# =========================

window = tk.Tk()
window.title("智慧任務管理系統")
window.geometry("760x560")
window.configure(bg="#f3f7fb")
window.resizable(False, False)


# 標題

title_label = tk.Label(
    window,
    text="📋 智慧任務管理系統",
    font=("Microsoft JhengHei", 20, "bold"),
    bg="#f3f7fb"
)

title_label.pack(pady=10)


# 時間顯示

clock_label = tk.Label(
    window,
    text="",
    font=("Microsoft JhengHei", 12),
    bg="#f3f7fb"
)

clock_label.pack()


# 輸入區

input_frame = tk.Frame(window, bg="#f3f7fb")
input_frame.pack(pady=10)


# 任務輸入

task_label = tk.Label(
    input_frame,
    text="任務：",
    font=("Microsoft JhengHei", 12),
    bg="#f3f7fb"
)

task_label.grid(row=0, column=0, padx=5)


task_entry = tk.Entry(
    input_frame,
    font=("Microsoft JhengHei", 12),
    width=30
)

task_entry.grid(row=0, column=1, columnspan=5, padx=5)


# 預設現在時間

now = datetime.datetime.now()


# 年

year_spinbox = tk.Spinbox(
    input_frame,
    from_=2024,
    to=2035,
    width=6,
    font=("Microsoft JhengHei", 11)
)

year_spinbox.delete(0, tk.END)

year_spinbox.insert(0, now.year)

year_spinbox.grid(row=1, column=0)


# 月

month_spinbox = tk.Spinbox(
    input_frame,
    from_=1,
    to=12,
    width=4,
    font=("Microsoft JhengHei", 11)
)

month_spinbox.delete(0, tk.END)
month_spinbox.insert(0, now.month)

month_spinbox.grid(row=1, column=1)


# 日

day_spinbox = tk.Spinbox(
    input_frame,
    from_=1,
    to=31,
    width=4,
    font=("Microsoft JhengHei", 11)
)

day_spinbox.delete(0, tk.END)
day_spinbox.insert(0, now.day)

day_spinbox.grid(row=1, column=2)


# 時

hour_spinbox = tk.Spinbox(
    input_frame,
    from_=0,
    to=23,
    width=4,
    font=("Microsoft JhengHei", 11)
)

hour_spinbox.delete(0, tk.END)
hour_spinbox.insert(0, now.hour)

hour_spinbox.grid(row=1, column=3)


# 分

minute_spinbox = tk.Spinbox(
    input_frame,
    from_=0,
    to=59,
    width=4,
    font=("Microsoft JhengHei", 11)
)

minute_spinbox.delete(0, tk.END)
minute_spinbox.insert(0, now.minute)

minute_spinbox.grid(row=1, column=4)


hint_label = tk.Label(
    input_frame,
    text="選擇 年 月 日 時 分 即可",
    font=("Microsoft JhengHei", 10),
    bg="#f3f7fb",
    fg="gray"
)

hint_label.grid(row=2, column=0, columnspan=5)


# 按鈕

button_frame = tk.Frame(window, bg="#f3f7fb")
button_frame.pack(pady=10)


add_button = tk.Button(
    button_frame,
    text="新增任務",
    font=("Microsoft JhengHei", 11),
    bg="#2f80ed",
    fg="white",
    width=12,
    command=add_task
)

add_button.grid(row=0, column=0, padx=5)


done_button = tk.Button(
    button_frame,
    text="標記完成",
    font=("Microsoft JhengHei", 11),
    bg="#27ae60",
    fg="white",
    width=12,
    command=mark_done
)

done_button.grid(row=0, column=1, padx=5)


delete_button = tk.Button(
    button_frame,
    text="刪除任務",
    font=("Microsoft JhengHei", 11),
    bg="#eb5757",
    fg="white",
    width=12,
    command=delete_task
)

delete_button.grid(row=0, column=2, padx=5)


refresh_button = tk.Button(
    button_frame,
    text="重新整理",
    font=("Microsoft JhengHei", 11),
    bg="#56ccf2",
    fg="white",
    width=12,
    command=refresh_listbox
)

refresh_button.grid(row=0, column=3, padx=5)


# 任務清單

listbox = tk.Listbox(
    window,
    font=("Microsoft JhengHei", 12),
    width=72,
    height=15
)

listbox.pack(pady=10)


# 初始化

refresh_listbox()
update_clock()
check_deadlines()


window.mainloop()
