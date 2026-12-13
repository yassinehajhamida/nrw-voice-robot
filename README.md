# Voice-controlled robot (GenAIxRobotics Challenge, NRW)

Code for the robot our team used at the GenAIxRobotics Challenge, National Robotics Weekend (IEEE), where we won first place. Team project with Yassine Haj Hamida, Oussema and Aziz Bounhas. The code was written by Yassine and his brother Oussema.

## How it works

1. Hold the space bar and say a command, for example "forward 50" or "turn left 90" (up to 5 seconds).
2. `python/voice_to_serial.py` records the audio and sends it to OpenAI's Whisper API, which returns the text.
3. The script looks for a keyword (forward, backward, left, right, stop) and the first number in the sentence, then sends a short command to the Arduino over serial.
4. `arduino/Motor_Drive/Motor_Drive.ino` reads the command and drives the two DC motors through the motor driver.

| Spoken | Sent | What the robot does |
|---|---|---|
| "forward 50" | `F50` | Drives forward for a time based on the distance |
| "backward 30" | `B30` | Drives backward the same way |
| "left 90" | `L90` | Turns left for a time based on the angle |
| "right 45" | `R45` | Turns right the same way |
| "stop" | `S` | Stops the motors |

Distances and angles are timed, not measured: there are no wheel encoders. The Arduino also has a `T` command (trace parking slots) that the voice script does not send.

## Run it

1. Upload `arduino/Motor_Drive/Motor_Drive.ino` to the Arduino. Check the motor pins at the top of the file match your wiring.
2. Install the Python packages: `pip install -r requirements.txt`
3. Set your OpenAI key in the `OPENAI_API_KEY` environment variable.
4. Change the serial port in `voice_to_serial.py` (`COM6`) to your Arduino's port, then run `python python/voice_to_serial.py`.

This is the code as it ran at the event, not cleaned up afterwards.
