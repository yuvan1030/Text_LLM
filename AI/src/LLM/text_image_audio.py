from gtts import gTTS
from pydub import AudioSegment
import textwrap
import os

text = """
Alright, let’s time travel through the history of computers — from huge room-filling machines to the tiny supercomputers in our pockets.
1. Pre-Computer Era – Before Electronics
	•	Abacus (~3000 BCE) First known tool for calculation, invented in Mesopotamia and refined in China.
	•	Mechanical Calculators (1600s–1800s) –
	•	Blaise Pascal’s Pascaline (1642) could add and subtract.
	•	Gottfried Wilhelm Leibniz’s Stepped Reckoner (1673) could multiply and divide.
	•	Charles Babbage (1830s) – Designed the Analytical Engine, considered the first concept of a programmable computer.
	•	Ada Lovelace – Wrote the first algorithm for the Analytical Engine, becoming the first computer programmer.

⸻

2. First Generation (1940s–1950s) – Vacuum Tubes
	•	ENIAC (1945) – First general-purpose electronic computer, built by John Presper Eckert and John Mauchly.
	•	EDVAC – Introduced stored-program concept.
	•	Used vacuum tubes for circuitry and punch cards for input/output.
	•	Very large, power-hungry, and prone to overheating.

⸻

3. Second Generation (1950s–1960s) – Transistors
	•	Replaced vacuum tubes with transistors → smaller, faster, and more reliable.
	•	Example: IBM 1401, UNIVAC II.
	•	Started using magnetic core memory and assembly languages.

⸻

4. Third Generation (1960s–1970s) – Integrated Circuits (ICs)
	•	Integrated circuits allowed multiple transistors on a single chip.
	•	Computers became smaller, more affordable, and faster.
	•	Example: IBM System/360.
	•	Emergence of operating systems and high-level programming languages like COBOL, FORTRAN.

⸻

5. Fourth Generation (1970s–Present) – Microprocessors
	•	1971: Intel 4004 – first microprocessor.
	•	Led to personal computers (PCs) – Apple II (1977), IBM PC (1981).
	•	Graphical User Interfaces (GUIs) became popular – Microsoft Windows, Apple Macintosh.

⸻

6. Fifth Generation (Present & Beyond) – AI & Quantum Computing
	•	Current computers use multi-core processors, GPUs, and are connected to the internet.
	•	Rise of AI, machine learning, and cloud computing.
	•	Future: Quantum computers (Google, IBM, D-Wave) aiming for massive processing power beyond classical limits.

⸻

💡 Fun fact: Your smartphone today is millions of times more powerful than the computers used during the Apollo moon landing in 1969.

⸻"""

# Split text into smaller chunks for gTTS
chunks = textwrap.wrap(text, 4000)  # gTTS limit is ~5000 chars, safe to use 4000

audio_files = []

for i, chunk in enumerate(chunks):
    tts = gTTS(chunk)
    filename = f"part_{i}.mp3"
    tts.save(filename)
    audio_files.append(filename)

# Combine all mp3 parts into one
combined = AudioSegment.empty()
for file in audio_files:
    combined += AudioSegment.from_mp3(file)

combined.export("full_test_audio.mp3", format="mp3")

# Cleanup temporary part files
for file in audio_files:
    os.remove(file)

print("Full audio saved as full_test_audio.mp3")