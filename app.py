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

timer = screen.create_text(140, 48, fill="#384733", font=("Courier", 28, "bold"))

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
    minutes, seconds = divmod(remaining, 60)
    screen.itemconfigure(timer, text=f"{minutes:02d}:{seconds:02d}")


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


def togglw_timer():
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


button = tk.Button(window, text="Start", width=16, command=togglw_timer)
button.pack(pady=(16, 0))

def change_duration():
    global session_second, remaining

    if deadline is not None:
        screen.itemconfigure(status, text="Press Stop first")
        return

    try:
        minutes = int(minutes_input.get())
    except ValueError:
        screen.itemconfigure(status, text="Enter a whole number")
        return

    if not 1 <= minutes <= 180:
        screen.itemconfigure(status, text="Enter 1–180 minutes")
        return

    session_second = minutes * 60
    remaining = session_second
    update_display()
    draw_cat(awake=False)
    screen.itemconfigure(status, text="Ready")
    button.configure(text="Start")


time_controls = tk.Frame(window, bg="#c9b7e8")
time_controls.pack(pady=(8, 0))

tk.Label(time_controls, text="Minutes", bg="#c9b7e8").pack(side="left")

minutes_input = tk.Entry(time_controls, width=5, justify="center")
minutes_input.insert(0, str(session_second // 60))
minutes_input.pack(side="left", padx=6)

tk.Button(time_controls, text="Set Time", command=change_duration).pack(side="left")


screen.tag_bind(timer, "<Button-1>", change_duration)
draw_cat(awake=False)
update_display()
screen.itemconfigure(status, text="Ready - * 0")
window.mainloop()