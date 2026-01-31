# Exam Mode Architecture

## Overview
This module implements a voice-first exam experience designed for visually impaired students. It emphasizes accessibility, offline capability, and a clear separation between exam logic and interaction handling.

## Components

### 1. `exam_session.py` (The Brain)
- **Role**: Manages the exam state.
- **Responsibilities**:
    - Keeps track of the current question index.
    - Stores student answers.
    - validatates options.
    - Calculates the final score.
- **State**: Pure Python object, easy to persist to a database or session cache later.

### 2. `exam_engine.py` (The Conductor)
- **Role**: Handles the interaction loop.
- **Responsibilities**:
    - **Output**: Uses `pyttsx3` for Text-to-Speech (TTS).
    - **Input**: Abstracts the input source. It prioritizes Speech Recognition (if available) but fails back to Keyboard input (CLI for now).
    - **Orchestration**:
        1. Reads Question.
        2. Waits for Command.
        3. Parsers Intent (e.g., "Option A", "Next", "Skip").
        4. Updates Session.
        5. Provides Audio Feedback.

### 3. `data.py` (The Content)
- **Role**: Provides the question bank.
- **Current State**: Hardcoded mock JSON data.
- **Future**: Validated JSON parsed from uploaded PDFs or DB queries.

## Data Flow
User Input (Voice/Key) -> `parse_intent()` -> `ExamSession.methods()` -> `tts_engine.say()`

## Accessibility Features
- **Confirmations**: Every answer is verbally confirmed ("You selected Option B").
- **No Auto-Advance**: User must explicitly command "Next" (prevents accidental skipping).
- **Control**: "Repeat" and "Skip" commands are always available.
- **Independence**: Works without a visual interface.

## Future Extensibility
- **Frontend Integration**: The `ExamSession` class is ready to be wrapped in FastAPI endpoints (`/start`, `/answer`, `/next`). The frontend would handle STT/TTS, sending only intents to the backend.
- **PDF Parsing**: Integrate with `exam_parser.py` to populate `ExamSession` with real content.
