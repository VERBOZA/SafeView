# SafeView

SafeView watches your screen while you play a video. When it sees an adult scene, it **blurs the screen and mutes the sound**, then brings both back when the scene is over.

Detection happens on your own computer. Your screen is not uploaded anywhere.

> **Important:** no filter is perfect. SafeView can miss scenes or blur normal ones, and a scene may show for a moment before the blur appears. Do not rely on it completely, especially with children.

## What you need
- A Windows 10 (version 2004 or newer) or Windows 11 computer
- Internet for the first start (it downloads an AI model of several hundred MB)

You do **not** need to install Python or know any programming.

## Install (5 steps)
1. Open the [Releases page](../../releases).
2. Under **Assets**, click the SafeView ZIP file to download it. (Not the one called "Source code".)
3. Open your **Downloads** folder, right-click the ZIP and choose **Extract All**, then **Extract**.
4. Open the extracted folder and find **SafeView.exe**. Keep all the other files next to it.
5. Double-click **SafeView.exe**.

If Windows shows "Windows protected your PC", this is because the app is not signed by a registered publisher. If you downloaded it from this page and trust it, click **More info**, then **Run anyway**.

## First start
SafeView has no main window. It appears as a small **green square near the clock**, at the bottom right. If you don't see it, click the **^** arrow there.

The first start can take several minutes. **The square turns up before SafeView is ready**, so always do the test below first.

## Test that it works
1. Right-click the green square and tick **Test mode (blur faces)**.
2. Open a photo or video showing a face.
3. The screen should blur and the sound should mute.
4. Close the photo. Both should come back after a few seconds.
5. **Turn Test mode off.**

If nothing blurs, wait a few minutes and try again. SafeView is not protecting you until this test works.

## Watch a video
1. Start SafeView.
2. Play your video in any app, on your **main screen**.
3. Leave SafeView running. That's all.

## Settings (right-click the green square)
| Option | What it does |
|---|---|
| Protection on | Untick to pause. The square turns gray. |
| Sensitivity | **High** catches more. **Low** blurs fewer normal scenes. |
| Keep blur for | How long the blur stays after a scene. |
| Strict mode | Also hides kissing and partly covered bodies. |
| Test mode | Blurs faces, only for testing. |
| Quit | Closes SafeView. |

You can also press **Ctrl + Shift + Q** to close it.

## Start automatically with Windows (optional)
1. Right-click **SafeView.exe** and create a shortcut (on Windows 11, click **Show more options** first).
2. Press **Windows key + R**, type `shell:startup` and press Enter.
3. Move the shortcut into the folder that opens.

## Problems
| Problem | Try this |
|---|---|
| Normal scenes are blurred | Set Sensitivity to **Low**, or turn Strict mode off. |
| Scenes are missed | Set Sensitivity to **High** and turn Strict mode on. |
| Blur stays too long | Choose a shorter **Keep blur for**. |
| Blur flickers | Choose a longer **Keep blur for**. |
| Sound stays muted | Click the speaker icon near the clock and unmute. |
| Video looks black or nothing is detected | Some streaming services block screen capture. |
| Computer is slow | Close other programs, or turn Strict mode off. |

Still stuck? Open an issue on the **Issues** tab. Say what happened and your Windows version. Please don't post adult images.

## For developers
Needs Python 3.12.

    py -3.12 -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    python safeview.py
    
## Feedback welcome
SafeView is a new project and I'd love to hear from you.

- Did it miss a scene or blur a normal one?
- Was any step hard to follow?
- What would you like it to do?

Share your thoughts on the [Issues page](../../issues). You need a free GitHub account. Please describe scenes in words and don't post adult images or screenshots.
    
## Author
Created by VERBOZA

## License
© 2026 VERBOZA. Released under the AGPL-3.0 license.
