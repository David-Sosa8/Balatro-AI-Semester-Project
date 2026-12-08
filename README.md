# Balatro-AI-Semester-Project
Contains files used to Complete the CSC 478 Final Project

The pipeline Jupiter notebook contains the full process from screenshot of the game to advice for gameplay strategies.

## main usage

Takes a screenshot of the game balatro, uses a computer vision model to detect cards and jokers in the screenshot, classifies each detected object, and sends the
game state to an LLM to give advice on what to do next.
