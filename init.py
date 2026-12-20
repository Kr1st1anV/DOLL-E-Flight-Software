import subprocess, signal, time, os

#CONSTANTS
CAM_PATH = "/dev/v4l/by-id/usb-...-video-index0"
RECORDING_CMD = ["ffmpeg", "-nostdin", "-loglevel", "warning",
       "-f", "v4l2", "-input_format", "mjpeg",
       "-framerate", "230", "-video_size", "1920x1080", "-i", CAM_PATH,
       "-c", "copy", "-f", "matroska", "/mnt/ssd/flight.mkv"]

# EM Driver
EMDRIVER_PIN = 0

# Indicator Lights
INDICATOR_PIN = 0

# Time Event 
TE_PIN = 0

#FUNCTIONS
def indicatorLights():
    # Shows which stage theyre in and any errors
    ### 
    # Power ON
    # Recording
    # Shaking
    # Finalizing
    # Errors
    ###
    return None

def checkTE():
    #Read that TE_PIN is on
    return

def startRecording():
    # new process group, so a Python crash doesn't take ffmpeg down with it
    return subprocess.Popen(RECORDING_CMD, start_new_session=True,
                            stderr=open("/mnt/ssd/ffmpeg.log", "ab"))

def stopRecording(p): #Tries to interupt terminal, but forces it if something fails
    p.send_signal(signal.SIGINT)        # lets ffmpeg finish the file cleanly
    try:
        p.wait(timeout=5)
    except subprocess.TimeoutExpired:
        p.kill() #Ends recording

def pullDownTray(): #What causes the shaking sequence
    return None

def writeAccelerometerData(f):
    f.write(line)
    f.flush()
    os.fsync(f.fileno())

#PRE-CHECK
os.path.ismount("/mnt/ssd") #Checks if NVMe is connected and can save data

#EXPERIMENT CODE
TE_Activated = 0
internalClock = 0
while TE_Activated:
    time.sleep(1)
    TE_Activated = checkTE(TE_PIN)

rec = startRecording() #Start Recording
f = open("/accelerometer/data.csv")

try:
    while True and internalClock <= 377:
        time.sleep(1)
        internalTime += 1
        if internalClock >= 80 and internalClock % 20 == 0: #Timing for shaking sequence
            pullDownTray()
        # Write data to ssd (should automattically be done)
        writeAccelerometerData(f)
        if rec.poll() is not None:      # ffmpeg died: restart into a new file
            rec = startRecording()
finally:
    stopRecording(rec)
    ret = close(f) #chek ret if not -1, else closing failed
#END OF EXPERIMENT