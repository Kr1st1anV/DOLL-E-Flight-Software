import itertools, os, signal, subprocess, threading, time
from gpiozero import DigitalInputDevice, OutputDevice


#CONSTANTS
CAM_PATH = ""
SSD = "/mnt/ssd"
EM_PIN, TE_PIN, STATUS_PINS = 17, 27, {"power": 5, "rec": 6, "shake": 13, "final": 19, "error": 26}
SHAKE_START, SHAKE_EVERY, END_T = 80, 20, 377      # seconds after TE (check these against the deck)

# Electromagentic Driver
em = OutputDevice(EM_PIN, initial_value=False)       # add an external pull-down too
#Time Event
te = DigitalInputDevice(TE_PIN, pull_up=False)
#Indicators
leds = {k: OutputDevice(p, initial_value=False) for k, p in STATUS_PINS.items()}
run = itertools.count(1)

#FUNCTIONS
def show(state):
    for k, d in leds.items():
        d.value = (k == state) #Sets state to 1

def start_recording():
    n = next(run)
    cmd = ["ffmpeg", "-nostdin", "-loglevel", "warning", "-f", "v4l2", "-input_format", "mjpeg",
           "-framerate", "230", "-video_size", "1920x1080", "-i", CAM_PATH, "-c", "copy",
           "-f", "segment", "-segment_time", "30", "-reset_timestamps", "1",
           f"{SSD}/flight_r{n}_%04d.mkv"]
    return subprocess.Popen(cmd, start_new_session=True,
                            stderr=open(f"{SSD}/ffmpeg_r{n}.log", "ab"))

def stop_recording(p):
    p.send_signal(signal.SIGINT)
    try: p.wait(timeout=5)
    except subprocess.TimeoutExpired: p.kill()

def read_accelerometer():
    return None

def accel_loop(stop, t0_holder):
    with open(f"{SSD}/accel.csv", "a") as f:
        last = time.monotonic()
        while not stop.is_set():
            sample = read_accelerometer()            # still need to finish this function
            f.write(f"{time.monotonic():.4f},{sample}\n")
            if time.monotonic() - last >= 1:
                f.flush()
                os.fsync(f.fileno())
                last = time.monotonic()
            time.sleep(0.001)

# ---- pre-check
# Checks if NMVe is mounter/connected correctly
show("power")
t_end = time.monotonic() + 60
while not os.path.ismount(SSD):
    if time.monotonic() > t_end: 
        show("error") 
    else:
        raise SystemExit("SSD not mounted")
    time.sleep(1)

rec = start_recording(); 
show("rec")
stop = threading.Event()
threading.Thread(target=accel_loop, args=(stop, None), daemon=True).start()
try:
    te.wait_for_active()                              # blocks until TE goes high
    t0 = time.monotonic()
    next_shake = SHAKE_START
    t_diff = time.monotonic() - t0
    while t_diff <= END_T:
        if rec.poll() is not None:                    # ffmpeg died: restart into new files
            rec = start_recording()
        if t_diff >= next_shake:
            em.blink(on_time=0.3, off_time=0, n=1, background=True)
            show("shake")
            next_shake += SHAKE_EVERY
        time.sleep(0.05)
    show("final")
finally:
    em.off()
    stop.set() #Stops accelerometer_loop on line 44
    stop_recording(rec)