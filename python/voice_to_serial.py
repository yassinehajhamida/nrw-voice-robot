import serial
import time
import keyboard
import pyaudio
import wave
from openai import OpenAI
import os
from datetime import datetime

# Initialize serial connection to Arduino (adjust COM port as needed)
ser = serial.Serial("COM6", 9600, timeout=1)  # Adjust to your Arduino port

# Initialize OpenAI client
client = OpenAI()  # reads the key from the OPENAI_API_KEY environment variable

# Audio recording parameters
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 16000
CHUNK = 1024
RECORD_SECONDS = 5  # Maximum recording duration

def send_command(command):
    """Send the command to the Arduino via serial."""
    ser.write(command.encode())  # Send command as byte string

def process_command(text):
    """Process the text command and format it for the robot."""
    print(f"Received command: {text}")
    
    text = text.lower()  # Convert to lowercase for easier matching
    
    if "forward" in text:
        distance = extract_number(text)
        command = f"F{distance}"  # Forward command with distance
        send_command(command)
    
    elif "backward" in text:
        distance = extract_number(text)
        command = f"B{distance}"  # Backward command with distance
        send_command(command)
    
    elif "left" in text:
        angle = extract_number(text)
        command = f"L{angle}"  # Left turn command with angle
        send_command(command)
    
    elif "right" in text:
        angle = extract_number(text)
        command = f"R{angle}"  # Right turn command with angle
        send_command(command)
        print('sending', command)
    
    elif "stop" in text:
        command = "S"  # Stop command
        send_command(command)
        print('sending', command)

def extract_number(text):
    """Extracts the first number found in the text."""
    words = text.split()
    for word in words:
        if word.isdigit():
            return int(word)
    return 0  # Default to 0 if no number is found

def record_audio(filename):
    """Record audio from the microphone and save to a file."""
    audio = pyaudio.PyAudio()
    
    stream = audio.open(format=FORMAT, channels=CHANNELS,
                        rate=RATE, input=True,
                        frames_per_buffer=CHUNK)
    
    print("Recording...")
    frames = []
    
    for _ in range(0, int(RATE / CHUNK * RECORD_SECONDS)):
        if not keyboard.is_pressed('space'):  # Stop recording if space is released
            break
        data = stream.read(CHUNK, exception_on_overflow=False)
        frames.append(data)
    
    print("Finished recording")
    
    stream.stop_stream()
    stream.close()
    audio.terminate()
    
    # Save the recorded data as a WAV file
    wf = wave.open(filename, 'wb')
    wf.setnchannels(CHANNELS)
    wf.setsampwidth(audio.get_sample_size(FORMAT))
    wf.setframerate(RATE)
    wf.writeframes(b''.join(frames))
    wf.close()

def transcribe_audio(filename):
    """Transcribe the audio file using Whisper API."""
    try:
        with open(filename, "rb") as audio_file:
            transcript = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file
            )
        return transcript.text
    except Exception as e:
        print(f"Error in transcription: {e}")
        return ""

def listen_for_commands():
    """Listens for voice commands and processes them using Whisper."""
    print("Press and hold space to record command, release to process...")
    
    while True:
        if keyboard.is_pressed('space'):
            # Generate a unique filename for each recording
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            audio_filename = f"command_{timestamp}.wav"
            
            # Record audio while space is held down
            record_audio(audio_filename)
            
            # Transcribe the audio
            command_text = transcribe_audio(audio_filename)
            
            # Process the command if transcription was successful
            if command_text.strip():
                print(f"Recognized: {command_text}")
                process_command(command_text)
            else:
                print("No command recognized.")
            
            # Clean up the audio file
            try:
                os.remove(audio_filename)
            except:
                pass
            
            # Small delay to prevent immediate re-recording
            time.sleep(0.5)

if __name__ == "__main__":
    try:
        listen_for_commands()
    except KeyboardInterrupt:
        print("Program interrupted.")
        ser.close()  # Close the serial connection when exiting