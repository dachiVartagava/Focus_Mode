# Focus App: Ultimate Productivity Guard

A powerful Python-based desktop application designed to eliminate distractions by enforcing focus sessions. This tool combines system-wide locking, website blocking, and a built-in Lofi radio to create an isolated environment for deep work.

## 🚀 Features

* **System-Wide Lockdown**: Blocks common multitasking hotkeys (Alt+Tab, Win+Tab, Alt+F4, etc.) and forces the app into a full-screen, "always-on-top" state.
* **Website Blocker**: Modifies the Windows `hosts` file to block distracting websites (social media, streaming, AI tools) via both IPv4 and IPv6.
* **The "Knight's Challenge" (Give Up Mechanism)**: To stop the timer early, the user must perfectly transcribe a famous stanza from the Georgian epic poem *"The Knight in the Panther's Skin"*.
* **Integrated Lofi Radio**: Stream live Lofi beats directly within the app to help you get into the "flow" state.
* **Automatic Admin Elevation**: Automatically requests Windows Administrator privileges required for modifying system files and blocking hotkeys.

## 🛠 Prerequisites

Before running the application, ensure you have the following installed:

* **Python 3.x**
* **Required Libraries**:
    ```bash
    pip install PyQt5 PyQtWebEngine keyboard
    ```
    *Note: The `keyboard` module requires administrative privileges to hook into system hotkeys.*

## 📂 Project Structure

* `main.py`: The core application script containing the UI logic and system-level hooks.
* `hosts`: The app interacts with `C:\Windows\System32\drivers\etc\hosts`.

## 🖥 How to Use

1.  **Run as Administrator**: Right-click your terminal or IDE and run it as Administrator, or simply run the script; it will prompt for UAC permission automatically.
2.  **Block Websites**: Click "Website Blocker" to select specific platforms (e.g., Facebook, YouTube) you want to restrict.
3.  **Start Focus Session**: 
    * Click **Block Entire System**. 
    * The app will go full-screen and lock your navigation hotkeys.
    * The 2-hour timer will begin.
4.  **Listen to Music**: Toggle the "Play Lofi" button for background music.
5.  **Unlocking**: 
    * Wait for the timer to expire.
    * **Emergency Exit**: Press `Ctrl + Shift + K` (Developer Hotkey).
    * **Give Up**: Click "Give up" (appears after a short delay) and type the requested text exactly as shown.

## ⚠️ Important Note

This application modifies system settings (DNS/Hosts file) and hooks into keyboard inputs. 
* **Website Blocking**: If you unblock a site and it still doesn't work, the app automatically runs `ipconfig /flushdns`, but you may also need to restart your browser.
* **Safety**: If you get "stuck" in full-screen mode, use the secret developer hotkey: `Ctrl + Shift + K`.

## 📜 License

This project was developed for personal productivity and educational purposes. Feel free to modify it for your own workflow!

---

### Credits
* **UI Framework**: PyQt5
* **Lofi Stream**: [laut.fm/lofi](http://lofi.stream.laut.fm/lofi)
* **Poetry**: Shota Rustaveli