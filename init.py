import subprocess, signal, time, os

#CONSTANTS
CAM_PATH = "/dev/v4l/by-id/usb-...-video-index0"
RECORDING_CMD = ["ffmpeg", "-nostdin", "-loglevel", "warning",
       "-f", "v4l2", "-input_format", "mjpeg",
       "-framerate", "230", "-video_size", "1920x1080", "-i", CAM_PATH,
       "-c", "copy", "-f", "matroska", "/mnt/ssd/flight.mkv"]

#FUNCTIONS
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

#PRE-CHECK
os.path.ismount("/mnt/ssd") #Checks if NVMe is connected and can save data

#EXPERIMENT CODE
internalClock = 0
rec = startRecording() #Start Recording

try:
    while True and internalClock <= 377:
        time.sleep(1)
        internalTime += 1
        if internalClock >= 80 and internalClock % 20 == 0: #Timing for shaking sequence
            pullDownTray()
        # Write data to ssd (should automattically be done)
        
        if rec.poll() is not None:      # ffmpeg died: restart into a new file
            rec = startRecording()
finally:
    stopRecording(rec)
#END OF EXPERIMENT