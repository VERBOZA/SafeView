# SafeView

A Windows app that blurs the screen and mutes the sound when it detects adult scenes.
All detection runs on your PC. Your screen is not uploaded anywhere.

**It can miss scenes and blur normal ones.** Do not rely on it completely.

## Run from source
Needs Windows 10 (2004) or newer and Python 3.12.

    py -3.12 -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    python safeview.py

The first start downloads an AI model, so it needs internet and takes a while.

## Use
Right-click the green square near the clock. Press Ctrl+Shift+Q to quit.
Only the main monitor is watched.

## License
AGPL-3.0
