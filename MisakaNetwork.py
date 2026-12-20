import tkinter
from PIL import Image, ImageTk
from datetime import datetime
import subprocess
import threading
import os


#Directory paths
SPRITES_DIR = ".\\MisakaSprites"
BACKGROUND_DIR = ".\\Backgrounds"
#default image paths
defaultBgIMage = f"{BACKGROUND_DIR}\\bg_morning.png"
defaultMisakaImage = f"{SPRITES_DIR}\\neutral.png"

#Outside the Main Loop
# 1. Create a window so we can see 👀
root = tkinter.Tk()

#Inside the Main Loop
root.title("Misaka Network // LAST ORDER TERMINAL")
root.geometry("1000x600")
# 2. widgets -- the thingies on the window 🪟
#Very nice color i found, the #7ac5cd, you can change it if you want from https://inventwithpython.com/blog/complete-list-tkinter-colors-valid-and-tested.html

#ok basically this ish is da top BAR!!! top BAR!!!!! RAHHHHH 🗣️
topBar = tkinter.Frame(root, bg="#7ac5cd", height=20)
topBar.pack(side="top", fill="x")
topBar.pack_propagate(False)
# we addin da label to da bar (top left)
topBarTitle = tkinter.Label(topBar, text="Misaka 20001", bg="#7ac5cd", fg="white", font=("Segoe UI", 10, "bold"))
topBarTitle.pack(side="left", padx=10, pady=4) #rember to pack after creating somethng like a lebel so it shows up on screen
#we're adding the date and time to the top right
topBarCurrentDateTime = tkinter.Label(topBar, text="", bg="#7ac5cd", fg="white", font=("Segoe UI", 10, "bold"))
topBarCurrentDateTime.pack(side="right", padx=10)

#here we take care of the main looking area (background)
#1. so for images first we initialize the image
canvas = tkinter.Canvas(root, width=1000, height=580, highlightthickness=0, bg="black")
canvas.pack(fill="both", expand=True)
backgroundImage = Image.open(f"{defaultBgIMage}").resize((1000, 600), Image.Resampling.LANCZOS)
#2. we convert it so tkinter can use it
canvas.tkBgImg = ImageTk.PhotoImage(backgroundImage)
#3. we add the new image into a label
backgroundItem = canvas.create_image(0, 0, anchor="nw", image=canvas.tkBgImg)
#reset the background path to be null
currentBackgroundPath = None # tracking the path of the image

def update_time_loop():
    global currentBackgroundPath
    #get the current time in military time
    now = datetime.now()
    
    hour = now.hour # get the current hour to determine timeframe for bg
    if 5 <= hour < 12:
        newBackground = f"{BACKGROUND_DIR}\\bg_morning.png"
    elif 12 <= hour < 17:
        newBackground = f"{BACKGROUND_DIR}\\bg_day.png"
    elif 17 <= hour < 21:
        newBackground = f"{BACKGROUND_DIR}\\bg_evening.png"
    else:
        newBackground = f"{BACKGROUND_DIR}\\bg_night.png"

    #set the background so it shows UP nga!!!!1!!!!11!!
    if newBackground != currentBackgroundPath:
        currentBackgroundPath = newBackground
        backgroundImage = Image.open(newBackground).resize((1000, 580), Image.Resampling.LANCZOS)
        canvas.tkBgImg = ImageTk.PhotoImage(backgroundImage)
        canvas.itemconfig(backgroundItem, image=canvas.tkBgImg)

    #get this for the current time to update
    current_time = now.strftime("%m-%d-%Y %I:%M %p")
    topBarCurrentDateTime.config(text=f"{current_time}")

    # 4. Schedule this function to run again in 1000ms (1 sec)
    root.after(1000, update_time_loop)
    return current_time

#we add Misaka Last order to the screen
# 1. Open and resize the image
lastOrder = Image.open(f"{defaultMisakaImage}").resize((300, 450), Image.Resampling.LANCZOS)
# 2. Convert it for Tkinter and store it on canvas
canvas.lastOrderTkImg = ImageTk.PhotoImage(lastOrder)
# 3. Draw directly onto the canvas (no Label = full PNG transparency!)
# (500, 510) centers her horizontally (half of 1000) and places her bottom 70px above the bottom (580 - 70)
lastOrder_item = canvas.create_image(500, 510, anchor="s", image=canvas.lastOrderTkImg)

#now we draw the dialoge box and the input area
#step 1 make a frame!!!!!!! and place it
uiFrame = tkinter.Frame(canvas, bg="#0d1b2a", bd=2, relief="ridge")
uiFrame.place(x=50, y=360, width=900, height=200)
#step 2 we create the dialogue box and frame it to be read only
dialogueBox = tkinter.Text(uiFrame, bg="#0d1b2a", fg="#e0fbfc", font=("Consolas", 10), wrap="word", bd=0, highlightthickness=0, height=4)
dialogueBox.pack(fill="both", expand=True, padx=10, pady=(8, 4))
dialogueBox.insert("1.0", "Misaka 20001: Terminal online! Says Misaka as she greets you!\n")
dialogueBox.config(state="disabled")  # Prevent typing directly in the output log
# 3. Input row at the bottom of the box
input_row = tkinter.Frame(uiFrame, bg="#1b263b")
input_row.pack(fill="x", padx=10, pady=(0, 8))

prompt_lbl = tkinter.Label(input_row, text=">", bg="#1b263b", fg="#7ac5cd", font=("Consolas", 11, "bold"))
prompt_lbl.pack(side="left", padx=(6, 4))

cmd_entry = tkinter.Entry(input_row, bg="#1b263b", fg="white", insertbackground="white", font=("Consolas", 10), bd=0)
cmd_entry.pack(side="left", fill="x", expand=True, ipady=4)
cmd_entry.focus_set()  # Auto-focuses input when the app opens


#BEWARE IDK TF IM DOING!!!!! chatgpity make this work NOW ZERG LEAVE THE TOKENS TO ME --
# 4. Helper function to write text & handle pressing Enter
def append_dialogue(text, add_gap=False):
    dialogueBox.config(state="normal")
    suffix = "\n\n" if add_gap else "\n"
    dialogueBox.insert("end", text + suffix)
    dialogueBox.see("end")
    dialogueBox.config(state="disabled")

current_dir = os.getcwd()

active_process = None
was_stopped = False

def stop_command(event=None):
    global active_process, was_stopped
    if active_process and active_process.poll() is None:
        was_stopped = True
        # /F = force kill, /T = kill child processes too (like ping/npm/python), /PID = process ID
        subprocess.run(
            f"taskkill /F /T /PID {active_process.pid}",
            shell=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        set_misaka_mood("annoyed")
        append_dialogue("Misaka 20001: Stopped! Process terminated immediately! Says Misaka firmly!", True)
        stop_btn.config(state="disabled", bg="#333333")

stop_btn = tkinter.Button(
    input_row,
    text="STOP",
    command=stop_command,
    bg="#333333",
    fg="white",
    activebackground="#d90429",
    activeforeground="white",
    font=("Consolas", 9, "bold"),
    bd=0,
    padx=10,
    state="disabled"  # Disabled until a command starts running
)
stop_btn.pack(side="right", padx=(6, 4), ipady=2)

# Optional: Also allow pressing Ctrl+C inside the input box to stop!
cmd_entry.bind("<Control-c>", stop_command)

def run_cmd_worker(command):
    global current_dir

    # Show thinking sprite while command runs
    root.after(0, set_misaka_mood, "thinking")

    if command.lower().startswith("cd "):
        target = command[3:].strip().strip('"')
        new_path = os.path.abspath(os.path.join(current_dir, target))
        if os.path.isdir(new_path):
            current_dir = new_path
            root.after(0, set_misaka_mood, "happy")
            root.after(0, append_dialogue, f"Misaka 20001: Moved to {current_dir}! Says Misaka!", True)
        else:
            root.after(0, set_misaka_mood, "sad")
            root.after(0, append_dialogue, "Misaka 20001: That folder doesn't exist! Says Misaka!", True)
        return


    global active_process, was_stopped
    was_stopped = False

    try:
        active_process = subprocess.Popen(
            command,
            shell=True,
            cwd=current_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        # Light up the STOP button while the process is active
        root.after(0, lambda: stop_btn.config(state="normal", bg="#e63946"))

        stdout, stderr = active_process.communicate(timeout=60)
        returncode = active_process.returncode

        # Turn off STOP button now that it finished
        root.after(0, lambda: stop_btn.config(state="disabled", bg="#333333"))

        # If the user hit STOP, stop_command() already printed the message
        if was_stopped:
            active_process = None
            return

        output = (stdout + stderr).strip()
        if not output:
            output = "(Command finished with no output)"

        if returncode == 0:
            mood = "happy"
            reaction = "Misaka 20001: Command succeeded! Says Misaka proudly!"
        else:
            mood = "sad"
            reaction = f"Misaka 20001: Uh oh, exit code {returncode}! Says Misaka worriedly!"

        root.after(0, set_misaka_mood, mood)
        root.after(0, append_dialogue, f"{output}\n\n{reaction}", True)

    except subprocess.TimeoutExpired:
        stop_command()
        root.after(0, set_misaka_mood, "shock")
        root.after(0, append_dialogue, "Misaka 20001: Command timed out after 60s! Says Misaka!", True)
    except Exception as e:
        root.after(0, lambda: stop_btn.config(state="disabled", bg="#333333"))
        root.after(0, set_misaka_mood, "shock")
        root.after(0, append_dialogue, f"Misaka 20001: Error running command: {e}", True)
    finally:
        active_process = None


def on_submit(event=None):
    user_text = cmd_entry.get().strip()
    if not user_text:
        return
    cmd_entry.delete(0, "end")

    if user_text.lower() in ("cls", "clear"):
        dialogueBox.config(state="normal")
        dialogueBox.delete("1.0", "end")
        dialogueBox.config(state="disabled")
        set_misaka_mood("neutral")
        return

    append_dialogue(f"{current_dir}> {user_text}")
    threading.Thread(target=run_cmd_worker, args=(user_text,), daemon=True).start()

cmd_entry.bind("<Return>", on_submit)


#determine Last order mood via what returns from cmd
current_mood = "neutral"
def set_misaka_mood(mood):
    global current_mood
    if mood == current_mood:
        return

    sprite_path = f"{SPRITES_DIR}\\{mood}.png"
    if not os.path.exists(sprite_path):
        sprite_path = f"{SPRITES_DIR}\\neutral.png"

    current_mood = mood
    img = Image.open(sprite_path).resize((300, 450), Image.Resampling.LANCZOS)
    canvas.lastOrderTkImg = ImageTk.PhotoImage(img)
    canvas.itemconfig(lastOrder_item, image=canvas.lastOrderTkImg)



# 3. Start the event loop to keep the window open (loop to keep it running!!!)
update_time_loop()
root.mainloop()