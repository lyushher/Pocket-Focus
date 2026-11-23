import tkinter as tk
from time import monotonic
from math import ceil
from pathlib import Path
from tkinter import simpledialog


FOCUS_SECONDS = 25 * 60
session_second = FOCUS_SECONDS
remaining = session_second


window = tk.Tk()
window.title("Pocket Focus")
window.configure(bg="#c9b7e8", padx=22, pady=22)
window.resizable(False, False)


screen = tk.Canvas(window, width=280, height=204, bg="#d9edc1",
                   highlightbackground="#403450", highlightthickness=5)
screen.pack()

screen.create_text(140, 20, text="P O C K E T  F O C U S", fill="#384733", font=("Courier", 12, "bold"))

timer = screen.create_text(159, 49, anchor="e", fill="#384733", font=("Courier", 25, "bold"))
seconds_display = screen.create_text(159, 49, anchor="w", fill="#536746", font=("Courier", 25, "bold"))

status = screen.create_text(140, 168, fill="#384733", font=("Courier", 12, "bold"))



cat = [
    ".D.....D.",
    ".DD...DD.",
    ".DPDDD P D.".replace(" ", ""),
    ".DYYYYD.",
    ".DYEYEYD.",
    ".DYYPYYD.",
    "..DDDDD..",
]

colors = {"D": "#403450", "Y": "#f4bd78", "P": "#e78694"}
remaining = FOCUS_SECONDS
deadline = None
scheduled_tick = None 
stars = 0


folder = Path(__file__).resolve().parent

star_image = tk.PhotoImage(master=window, file=str(folder/ "star.png"))
star_image = star_image.subsample(32, 32)
                           
screen.create_image(121, 190, image=star_image)
star_count = screen.create_text(135, 190, text="x 0", anchor="w", fill="#384733", font=("Courier", 12, "bold"))


def load_frames(filename, count):
    return [tk.PhotoImage(
        master=window,
        file=str(folder/filename),
        format=f"gif -index {index}",
    ).subsample(2, 2)
    for index in range(count)
]

sleep_frames = load_frames("sleep_cat.gif", 11)
awake_frames = load_frames("awake_cat.gif", 3)
cat_job = None

def draw_cat(awake):
    global cat_job

    if cat_job is not None:
        window.after_cancel(cat_job)

    screen.delete("cat")
    frames = awake_frames if awake else sleep_frames
    cat_sprite = screen.create_image(140, 113, image=frames[0], tags="cat")

    def animate(index):
        global cat_job
        screen.itemconfigure(cat_sprite, image=frames[index])
        next_index = (index + 1) % len(frames)
        cat_job = window.after(100, animate, next_index)

    animate(0)


def update_display():
    hours, rest = divmod(remaining, 3600)
    minutes, seconds = divmod(rest, 60)

    screen.itemconfigure(timer, text=f"{hours:02d}:{minutes:02d}")
    screen.itemconfigure(seconds_display, text=f":{seconds:02d}")
    

def tick():
    global remaining, deadline, scheduled_tick, stars

    remaining = max(0, ceil(deadline - monotonic()))
    update_display()

    if remaining ==0:
        deadline = None
        scheduled_tick = None
        stars += 1
        screen.itemconfigure(star_count, text=f"x {stars}")
        draw_cat(awake=True)
        screen.itemconfigure(status, text=f"Time Over! * {stars}")
        button.configure(text="Start Again")

    else:
        scheduled_tick = window.after(100, tick)


def toggle_timer():
    global remaining, deadline, scheduled_tick

    if deadline is not None:
        remaining = max(0, ceil(deadline - monotonic()))
        window.after_cancel(scheduled_tick)
        if remaining == 0:
            tick()
            return
        deadline = None
        scheduled_tick = None
        update_display()
        screen.itemconfigure(status, text=f"Stopped - * {stars}")
        button.configure(text="Continue")
        return

    if remaining == 0:
        remaining = FOCUS_SECONDS

    deadline = monotonic() + remaining
    draw_cat(awake=False)
    screen.itemconfigure(status, text=f"Focus Time - * {stars}")
    button.configure(text="Stop")
    tick()
    

controls = tk.Frame(window, bg="#c9b7e8")
controls.pack(pady=(14, 0))


def duration_field(label, value):
    field = tk.Frame(controls, bg="#c9b7e8")
    field.pack(side="left", padx=5)

    tk.Label(
        field, text=label, bg="#c9b7e8", fg="#403450",
        font=("Courier", 9, "bold"),
    ).pack(pady=(0, 3))

    edge = tk.Frame(field, bg="#554368", padx=2, pady=2)
    edge.pack()

    entry = tk.Entry(
        edge, width=3, justify="center", relief="flat", bd=0,
        bg="#e9def7", fg="#403450", insertbackground="#403450",
        font=("Courier", 15, "bold"), highlightthickness=0,
    )
    entry.insert(0, f"{value:02d}")
    entry.pack(ipady=3)
    return entry


def start_or_resume():
    global session_second, remaining

    if button.cget("text") in ("Start", "Start Again"):
        try:
            hours = int(hours_input.get())
            minutes = int(minutes_input.get())
        except ValueError:
            screen.itemconfigure(status, text="Enter whole numbers")
            return

        if not (0 <= hours <= 99 and 0 <= minutes <= 59):
            screen.itemconfigure(status, text="Hours 0–99 / Minutes 0–59")
            return

        duration = hours * 3600 + minutes * 60
        if duration == 0:
            screen.itemconfigure(status, text="Set at least 1 minute")
            return

        session_second = duration
        remaining = duration

    toggle_timer()


default_hours, default_minutes = divmod(FOCUS_SECONDS // 60, 60)
hours_input = duration_field("HOURS", default_hours)
minutes_input = duration_field("MINUTES", default_minutes)

shadow = tk.Frame(controls, bg="#403450")
shadow.pack(side="left", padx=(9, 0), pady=(14, 0))

button = tk.Label(
    shadow, text="Start", width=11, bg="#554368", fg="#fff5ff",
    font=("Courier", 12, "bold"), padx=4, pady=5,
    cursor="hand2", takefocus=True,
)
button.pack(padx=(0, 3), pady=(0, 3))
button.bind("<Button-1>", lambda event: start_or_resume())
button.bind("<Return>", lambda event: start_or_resume())
button.bind("<space>", lambda event: start_or_resume())

draw_cat(awake=False)
update_display()
screen.itemconfigure(status, text="Ready")
window.mainloop()