# IronEyeTalk
 
![IronEyeTalk](assets/banner.svg)

[فارسی](README.fa.md)

Experimental offline webcam-based assistive communication prototype. Includes Persian and English keyboards, nine-point calibration, key validation, dwell selection, word suggestions, quick phrases and Windows speech requests. Not a medical device or a substitute for a reliable communication aid. Real gaze accuracy has not been validated in this release environment.

## Run
Install 64-bit Python 3.11 with Tkinter on Windows, then run `INSTALL_AND_RUN.bat`. Subsequent launches: `RUN.bat`. Use FA / EN to change language. Start the camera and calibrate before gaze selection. Speech requires an installed matching Windows voice. Camera stays local. Settings are stored in config; do not publish them. Installation requires internet; runtime does not. Portable runtime bootstrap files are retained for reference only.

## Screenshots
Actual Tk interface on Linux virtual display, camera off; no simulated tracking.

![English](screenshots/en.png)
![Persian](screenshots/fa.png)

## Architecture
Tkinter UI → OpenCV camera → MediaPipe iris features → NumPy ridge regression → dwell selection. Word suggestions use local dictionaries. Windows System.Speech is invoked in a separate process.

## About the Creator & AI-Assisted Development
**Iron Crow — Unity Game Developer & AI-Assisted Project Engineer**

My primary professional specialization is game development in Unity. I engineered the concept, requirements, workflows, design decisions, roadmap and direction. Coding and implementation were carried out with assistance from OpenAI GPT / ChatGPT under my direction. All projects in my GitHub portfolio are AI-assisted creations.

**Project Engineering & Direction:** Iron Crow  
**Coding & Implementation Assistance:** OpenAI GPT / ChatGPT  
**Human Engineering × Artificial Intelligence**
