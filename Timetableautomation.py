import tkinter as tk
from tkinter import ttk
import csv

# ------------------ DATA ------------------

days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
slots = ["9-10", "10-11", "11-12", "1-2", "2-3"]
rooms = ["R101", "R102", "Lab1"]

classes = {
    "CSE": {
        "Maths": {"faculty": "Dr. A", "hours": 3, "type": "theory"},
        "DSA Lab": {"faculty": "Dr. C", "hours": 2, "type": "lab"},
        "Physics": {"faculty": "Dr. B", "hours": 3, "type": "theory"}
    },
    "IT": {
        "Maths": {"faculty": "Dr. A", "hours": 3, "type": "theory"},
        "DBMS": {"faculty": "Dr. D", "hours": 3, "type": "theory"},
        "Web Lab": {"faculty": "Dr. E", "hours": 2, "type": "lab"}
    }
}

faculty_availability = {
    "Dr. A": ["Monday", "Tuesday", "Wednesday", "Thursday"],
    "Dr. B": ["Monday", "Wednesday", "Friday"],
    "Dr. C": ["Tuesday", "Thursday", "Friday"],
    "Dr. D": ["Monday", "Tuesday", "Friday"],
    "Dr. E": ["Wednesday", "Thursday", "Friday"]
}

# ------------------ CORE ENGINE ------------------

def is_safe(cls, subject, faculty, day, slot, room,
            timetable, teacher_schedule, room_schedule):

    if timetable[cls][(day, slot)] is not None:
        return False
    if (faculty, day, slot) in teacher_schedule:
        return False
    if (room, day, slot) in room_schedule:
        return False
    if day not in faculty_availability[faculty]:
        return False
    return True


def schedule_class(cls, timetable, teacher_schedule, room_schedule):
    subjects = list(classes[cls].items())

    for subject, details in subjects:
        faculty = details["faculty"]
        hours = details["hours"]
        subject_type = details["type"]
        assigned = 0

        for day in days:
            for i in range(len(slots)):

                if assigned >= hours:
                    break

                slot = slots[i]

                # LAB (needs consecutive slots)
                if subject_type == "lab" and i < len(slots)-1:
                    next_slot = slots[i+1]

                    if is_safe(cls, subject, faculty, day, slot, "Lab1",
                               timetable, teacher_schedule, room_schedule) and \
                       is_safe(cls, subject, faculty, day, next_slot, "Lab1",
                               timetable, teacher_schedule, room_schedule):

                        timetable[cls][(day, slot)] = f"{subject}\n{faculty}\nLab1"
                        timetable[cls][(day, next_slot)] = f"{subject}\n{faculty}\nLab1"

                        teacher_schedule[(faculty, day, slot)] = True
                        teacher_schedule[(faculty, day, next_slot)] = True
                        room_schedule[("Lab1", day, slot)] = True
                        room_schedule[("Lab1", day, next_slot)] = True

                        assigned += 2

                # THEORY
                elif subject_type == "theory":
                    for room in rooms:
                        if room != "Lab1" and is_safe(cls, subject, faculty, day, slot,
                                                      room, timetable,
                                                      teacher_schedule, room_schedule):

                            timetable[cls][(day, slot)] = f"{subject}\n{faculty}\n{room}"
                            teacher_schedule[(faculty, day, slot)] = True
                            room_schedule[(room, day, slot)] = True

                            assigned += 1
                            break

    return timetable


def generate_timetable():
    timetable = {}
    teacher_schedule = {}
    room_schedule = {}

    for cls in classes:
        timetable[cls] = {}
        for day in days:
            for slot in slots:
                timetable[cls][(day, slot)] = None

    # IMPORTANT: schedule ALL classes with shared teacher/room tracking
    for cls in classes:
        schedule_class(cls, timetable, teacher_schedule, room_schedule)

    return timetable


# ------------------ GUI ------------------

def show_timetable():
    cls = class_var.get()
    timetable = generate_timetable()

    for widget in table_frame.winfo_children():
        widget.destroy()

    tk.Label(table_frame, text="Day/Time", borderwidth=1,
             relief="solid", width=12).grid(row=0, column=0)

    for i, slot in enumerate(slots):
        tk.Label(table_frame, text=slot, borderwidth=1,
                 relief="solid", width=15).grid(row=0, column=i+1)

    for r, day in enumerate(days):
        tk.Label(table_frame, text=day, borderwidth=1,
                 relief="solid", width=12).grid(row=r+1, column=0)

        for c, slot in enumerate(slots):
            entry = timetable[cls][(day, slot)]
            text = entry if entry else "Free"
            tk.Label(table_frame, text=text,
                     borderwidth=1, relief="solid",
                     width=15, height=4).grid(row=r+1, column=c+1)


root = tk.Tk()
root.title("Multi-Class Time Table Automation")
root.geometry("1000x600")

title = tk.Label(root, text="Advanced Multi-Class Time Table Automation",
                 font=("Arial", 18))
title.pack(pady=10)

class_var = tk.StringVar()
class_dropdown = ttk.Combobox(root,
                              textvariable=class_var,
                              values=list(classes.keys()),
                              state="readonly")
class_dropdown.pack(pady=10)
class_dropdown.current(0)

generate_btn = tk.Button(root,
                         text="Generate Timetable",
                         command=show_timetable)
generate_btn.pack(pady=10)

table_frame = tk.Frame(root)
table_frame.pack()

root.mainloop()