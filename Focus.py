# -*- coding: utf-8 -*-
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtWidgets import QVBoxLayout,QLabel
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent
from PyQt5.QtCore import QUrl
import sys
from PyQt5 import QtWebEngineWidgets
import keyboard   
import ctypes
import os

def is_admin():
    try:
        # ამოწმებს აქვს თუ არა პროგრამას ადმინისტრატორის უფლება
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def run_as_admin():
    if is_admin():
        # თუ უკვე ადმინისტრატორია, არაფერს ვაკეთებთ
        return True
    else:
        # თუ არ არის, ვუშვებთ პროგრამას თავიდან ადმინისტრატორის უფლებით
        # sys.executable არის python.exe-ს მისამართი
        # sys.argv[0] არის შენი .py ფაილის მისამართი
        script = os.path.abspath(sys.argv[0])
        params = ' '.join(sys.argv[1:])
        
        # "runas" ბრძანება იწვევს Windows-ის UAC (Yes/No) ფანჯარას
        ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, f'"{script}" {params}', None, 1)
        return False

import os
import subprocess

class blockwebsite_window(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("საიტების მართვის პანელი")
        self.resize(450, 600)
        self.hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
        self.redirect_ip = "127.0.0.1"
        
        # პოტენციური საიტების სია
        self.available_sites = ["www.facebook.com", "www.youtube.com", "www.instagram.com", "www.tiktok.com", "www.reddit.com","x.com","www.linkedin.com","www.pinterest.com","www.snapchat.com","www.netflix.com","www.twitch.tv","www.disneyplus.com","www.hulu.com","www.9gag.com","www.quora.com","www.tumblr.com","www.gemini.google.com","www.chatgpt.com","www.claude.ai","www.copilot.microsoft.com"]
        self.checkboxes = []

        self.init_ui()
        self.refresh_blocked_list()

    def init_ui(self):
        layout = QVBoxLayout()

        # --- ზედა სექცია: ასარჩევი საიტები ---
        layout.addWidget(QLabel("<b>აირჩიეთ საიტები დასაბლოკად:</b>"))
        for site in self.available_sites:
            cb = QtWidgets.QCheckBox(site)
            layout.addWidget(cb)
            self.checkboxes.append(cb)

        self.add_btn = QtWidgets.QPushButton("🚫 მონიშნულების დაბლოკვა")
        self.add_btn.setStyleSheet("background-color: #e74c3c; color: white; padding: 8px; font-weight: bold;")
        self.add_btn.clicked.connect(self.block_selected)
        layout.addWidget(self.add_btn)

        layout.addSpacing(20)
        layout.addWidget(QtWidgets.QFrame()) # გამყოფი ხაზი

        # --- ქვედა სექცია: ამჟამად დაბლოკილები ---
        layout.addWidget(QLabel("<b>ამჟამად დაბლოკილია (hosts ფაილში):</b>"))
        self.blocked_list_widget = QtWidgets.QListWidget()
        layout.addWidget(self.blocked_list_widget)

        self.remove_btn = QtWidgets.QPushButton("✅ მონიშნულის განბლოკვა (წაშლა)")
        self.remove_btn.setStyleSheet("background-color: #2ecc71; color: white; padding: 8px; font-weight: bold;")
        self.remove_btn.clicked.connect(self.unblock_selected)
        layout.addWidget(self.remove_btn)

        self.setLayout(layout)

    def refresh_blocked_list(self):
        """კითხულობს ფაილს და ანახლებს სიას ეკრანზე დუბლიკატების გარეშე"""
        self.blocked_list_widget.clear()
        blocked_sites = set() # Set-ს ვიყენებთ დუბლიკატების თავიდან ასაცილებლად
        
        try:
            if os.path.exists(self.hosts_path):
                with open(self.hosts_path, 'r') as file:
                    for line in file:
                        line = line.strip()
                        # ვამოწმებთ, იწყება თუ არა ხაზი რომელიმე ბლოკირების IP-ით
                        if line.startswith("0.0.0.0") or line.startswith("::1") or line.startswith("127.0.0.1"):
                            # ვიღებთ მხოლოდ საიტის სახელს (მეორე ელემენტს ხაზში)
                            parts = line.split()
                            if len(parts) > 1:
                                site = parts[1]
                                blocked_sites.add(site)
            
            # ვამატებთ გასუფთავებულ სიას ვიჯეტში
            for site in sorted(blocked_sites):
                self.blocked_list_widget.addItem(site)
                
        except Exception as e:
            print(f"Error reading hosts: {e}")

    def block_selected(self):
        try:
            with open(self.hosts_path, 'a') as file:
                for cb in self.checkboxes:
                    if cb.isChecked():
                        site = cb.text()
                        items = [self.blocked_list_widget.item(i).text() for i in range(self.blocked_list_widget.count())]
                        
                        if site not in items:
                            # ვბლოკავთ IPv4-ით (0.0.0.0 უფრო სწრაფია ვიდრე 127.0.0.1)
                            file.write(f"0.0.0.0 {site}\n")
                            file.write(f"0.0.0.0 {site.replace('www.', '')}\n")
                            
                            # ვბლოკავთ IPv6-ით (აუცილებელია თანამედროვე Windows-ისთვის)
                            file.write(f"::1 {site}\n")
                            file.write(f"::1 {site.replace('www.', '')}\n")
            
            self.flush_dns()
            self.refresh_blocked_list()
            QtWidgets.QMessageBox.information(self, "შესრულდა", "ბლოკირება გაძლიერებულია (IPv4 + IPv6)!")
        except PermissionError:
            QtWidgets.QMessageBox.critical(self, "შეცდომა", "გაუშვით ადმინისტრატორის სახელით!")

    def unblock_selected(self):
        """შლის არჩეულ საიტს სიიდან და ფაილიდან"""
        selected_item = self.blocked_list_widget.currentItem()
        if not selected_item:
            return

        site_to_remove = selected_item.text()
        
        try:
            with open(self.hosts_path, 'r') as file:
                lines = file.readlines()
            
            with open(self.hosts_path, 'w') as file:
                for line in lines:
                    # ვტოვებთ ყველა ხაზს, გარდა იმისა, რომელიც შეიცავს წასაშლელ საიტს
                    if site_to_remove not in line:
                        file.write(line)
            
            self.flush_dns()
            self.refresh_blocked_list()
            QtWidgets.QMessageBox.information(self, "შესრულდა", f"{site_to_remove} განიბლოკა!")
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "შეცდომა", f"ვერ წაიშალა: {e}")

    def flush_dns(self):
        """ასუფთავებს DNS ქეშს, რომ ცვლილება მაშინვე აისახოს"""
        subprocess.run(["ipconfig", "/flushdns"], capture_output=True, shell=True)
class Ui_form(object):
    def setupUi(self, form):
        self.main_form = form 
        form.setObjectName("form")
        form.resize(609, 427)
        self.centralwidget = QtWidgets.QWidget(form)
        self.centralwidget.setObjectName("centralwidget")
        
        # საიდუმლო ღილაკი გასათიშად (მხოლოდ დეველოპერისთვის)
        keyboard.add_hotkey('ctrl+shift+k', self.unblocksystem)
        
        # Label
        self.label = QtWidgets.QLabel(self.centralwidget)
        self.label.setGeometry(QtCore.QRect(180, 20, 211, 41))
        font = QtGui.QFont()
        font.setPointSize(16)
        font.setBold(True)
        font.setWeight(75)
        self.label.setFont(font)
        self.label.setObjectName("label")
        
        # Block System Button
        self.block_system = QtWidgets.QPushButton(self.centralwidget)
        self.block_system.setGeometry(QtCore.QRect(230, 270, 141, 23))
        self.block_system.setCursor(QtGui.QCursor(QtCore.Qt.OpenHandCursor))
        self.block_system.setStyleSheet("""
            QPushButton { 
                background-color: #d12a2a; 
                color: white; 
                border-radius: 10px; 
                padding: 5px; 
            } 
            QPushButton:hover { 
                background-color: #fa0202; 
            }
        """)
        self.block_system.setObjectName("block_system")
        self.block_system.clicked.connect(self.blocksystem)

        # Give Up Button (თავიდან დამალულია)
        self.give_up_btn = QtWidgets.QPushButton(self.centralwidget)
        self.give_up_btn.setGeometry(QtCore.QRect(230, 310, 141, 23)) # Block System-ის ქვემოთ
        self.give_up_btn.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
        self.give_up_btn.setStyleSheet("""
            QPushButton { 
                background-color: #555555; 
                color: white; 
                border-radius: 10px; 
                padding: 5px; 
            } 
            QPushButton:hover { 
                background-color: #333333; 
            }
        """)
        self.give_up_btn.setObjectName("give_up_btn")
        self.give_up_btn.setText("Give up")
        self.give_up_btn.setVisible(False) # ვმალავთ სტარტზე
        self.give_up_btn.clicked.connect(self.give_up_action)
        
        # Progress Bar
        self.progressBar = QtWidgets.QProgressBar(self.centralwidget)
        self.progressBar.setGeometry(QtCore.QRect(20, 370, 561, 23))
        self.progressBar.setProperty("value", 0)
        self.progressBar.setObjectName("progressBar")
        
        # Website Blocker
        self.website_blocker = QtWidgets.QPushButton(self.centralwidget)
        self.website_blocker.setGeometry(QtCore.QRect(30, 270, 111, 23))
        self.website_blocker.setStyleSheet("QPushButton{background:#d12a2a; color:white; border-radius:10px;}")
        self.website_blocker.setObjectName("website_blocker")
        self.website_blocker.clicked.connect(self.blockwebsite)
        
        # App Blocker
        self.app_blocker = QtWidgets.QPushButton(self.centralwidget)
        self.app_blocker.setGeometry(QtCore.QRect(440, 270, 101, 23))
        self.app_blocker.setStyleSheet("QPushButton { background-color: #f38507; color: white; border-radius: 10px; padding: 5px; }")
        self.app_blocker.setObjectName("app_blocker")
        # Lofi Radio ღილაკი
        self.music_btn = QtWidgets.QPushButton(self.centralwidget)
        self.music_btn.setGeometry(QtCore.QRect(30, 20, 120, 30))
        self.music_btn.setStyleSheet("""
            QPushButton { background-color: #8e44ad; color: white; border-radius: 10px; font-weight: bold;}
            QPushButton:hover { background-color: #9b59b6; }
        """)
        self.music_btn.setText("🎵 Play Lofi")
        self.music_btn.setObjectName("music_btn")
        self.music_btn.clicked.connect(self.toggle_music)

        # QMediaPlayer ინიციალიზაცია
        self.player = QMediaPlayer()
        
        # პირდაპირი Lofi რადიოს MP3 სტრიმის ლინკი (ვიდეოს გარეშე)
        audio_url = QUrl("http://lofi.stream.laut.fm/lofi")
        self.player.setMedia(QMediaContent(audio_url))
        self.is_playing = False # მუსიკის სტატუსი

       

        
        # LCD Timer Display
        self.timer_display = QtWidgets.QLCDNumber(self.centralwidget)
        self.timer_display.setGeometry(QtCore.QRect(220, 110, 150, 71))
        self.timer_display.setDigitCount(8) 
        self.timer_display.setObjectName("timer_display")
        self.timer_display.display("02:00:00")

        form.setCentralWidget(self.centralwidget)

        # ტაიმერის ცვლადები
        self.total_time = 7200 # 2 საათი
        self.remaining_time = self.total_time 
        self.give_up_delay = 10 # 10 წამი ტესტისთვის (ნამდვილი აპლიკაციისთვის ჩაწერე 600)
        self.qtimer = QtCore.QTimer()
        self.qtimer.timeout.connect(self.update_timer)

        self.retranslateUi(form)
        QtCore.QMetaObject.connectSlotsByName(form)

    def retranslateUi(self, form):
        _translate = QtCore.QCoreApplication.translate
        form.setWindowTitle(_translate("form", "Focus App"))
        self.label.setText(_translate("form", "Don't Procrastinate"))
        self.block_system.setText(_translate("form", "Block Entire System"))
        self.website_blocker.setText(_translate("form", "Website Blocker"))
        self.app_blocker.setText(_translate("form", "App Blocker"))

    def block_hotkeys(self):
        self.blocked_keys = ['left windows', 'right windows', 'alt', 'tab', 'esc']
        for key in self.blocked_keys:
            try:
                keyboard.block_key(key)
            except Exception as e:
                print(f"ვერ დაიბლოკა ღილაკი {key}: {e}")

        keyboard.add_hotkey('alt+tab', lambda: None, suppress=True)
        keyboard.add_hotkey('ctrl+esc', lambda: None, suppress=True)
        keyboard.add_hotkey('win+tab', lambda: None, suppress=True)
        keyboard.add_hotkey('alt+f4', lambda: None, suppress=True)
        keyboard.add_hotkey('ctrl+alt+delete', lambda: None, suppress=True)

    def unblock_hotkeys(self):
        try:
            keyboard.unhook_all()
            print("ყველა ღილაკი განთავისუფლებულია.")
        except:
            pass

    def update_timer(self):
        if self.remaining_time > 0:
            self.remaining_time -= 1
            
            hours = self.remaining_time // 3600
            minutes = (self.remaining_time % 3600) // 60
            seconds = self.remaining_time % 60
            
            time_str = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
            self.timer_display.display(time_str)
            
            progress = int(((self.total_time - self.remaining_time) / self.total_time) * 100)
            self.progressBar.setValue(progress)

            # ვამოწმებთ, გავიდა თუ არა დაწესებული დრო Give Up ღილაკის გამოსაჩენად
            elapsed_time = self.total_time - self.remaining_time
            if elapsed_time >= self.give_up_delay and not self.give_up_btn.isVisible():
                self.give_up_btn.setVisible(True)

        else:
            self.qtimer.stop()
            self.unblocksystem()

    def give_up_action(self):
        # ვეფხისტყაოსნის ტექსტი (ჯობია ახალი ხაზებით \n იყოს დაყოფილი სილამაზისთვის)
        target_text = (
            "დაჯდა წერად ანდერძისად, საბრალოსა საუბრისად:\n"
            "ე მეფეო, გავიპარვი ძებნად ჩემგან საძებრისად!\n"
            "ვერ დავდგები შეუყრელად ჩემდა ცეცხლთა მომდებრისად;\n"
            "შემინდევ და წამატანე მოწყალება ღმრთაებრისად.\n\n"
            "ვიცი, ბოლოდ არ დამიგმობ ამა ჩემსა განზრახულსა.\n"
            "კაცი ბრძენი ვერ გასწირავს მოყვარესა მოყვარულსა;\n"
            "მე სიტყვასა ერთსა გკადრებ, პლატონისგან სწავლა-თქმულსა:\n"
            "სიცრუე და ორპირობა ავნებს ხორცსა, მერმე სულსა"
        )
        
        # ვხსნით Multi-line შეყვანის ფანჯარას
        text, ok = QtWidgets.QInputDialog.getMultiLineText(
            self.main_form,
            "დანებება",
            f"გათიშვისთვის ზუსტად გადაწერე ეს ტექსტი:\n\n{target_text}",
            ""
        )
        
        if ok:
            # ლოგიკა: ვადარებთ მხოლოდ ასოებსა და პუნქტუაციას, ვაიგნორებთ ყველა "Space"-ს და "Enter"-ს.
            # ეს გამორიცხავს შეცდომებს, თუ მომხმარებელმა სადმე ზედმეტი ჰარი დასვა.
            cleaned_target = "".join(target_text.split())
            cleaned_input = "".join(text.split())

            if cleaned_input == cleaned_target:
                self.qtimer.stop()
                self.unblocksystem()
            else:
                QtWidgets.QMessageBox.warning(self.main_form, "შეცდომა", "ტექსტი არასწორია! დაბრუნდი სამუშაოსთან.")

    def blocksystem(self):
        self.main_form.setWindowFlags(QtCore.Qt.WindowStaysOnTopHint | QtCore.Qt.FramelessWindowHint)
        self.main_form.showFullScreen()
        self.block_hotkeys()
        
        # ღილაკს ვაქრობთ თავიდან (თუ განმეორებით რთავს)
        self.give_up_btn.setVisible(False)
        self.qtimer.start(1000)
    def toggle_music(self):
        if not self.is_playing:
            self.player.play()
            self.music_btn.setText("⏸ Pause Lofi")
            self.is_playing = True
        else:
            self.player.pause()
            self.music_btn.setText("🎵 Play Lofi")
            self.is_playing = False

    def unblocksystem(self):
        self.unblock_hotkeys()
        self.main_form.setWindowFlags(QtCore.Qt.Window)
        self.main_form.showNormal()
        self.give_up_btn.setVisible(False) # მოხსნისას ღილაკი ისევ ქრება
        
        if self.remaining_time > 0:
            QtWidgets.QMessageBox.information(self.main_form, "Focus", "შენ დანებდი. სისტემა ღიაა.")
        else:
            QtWidgets.QMessageBox.information(self.main_form, "Focus", "დრო ამოიწურა! თავისუფალი ხარ.")
    def blockwebsite(self):
        # ვიძახებ ახალი ფანჯარი კლასს
        self.new_window = blockwebsite_window()
        self.new_window.show()
        


if __name__ == "__main__":
    # ჯერ ვამოწმებთ ადმინისტრატორის უფლებას
    if run_as_admin():
        # თუ ადმინისტრატორია (ან მომხმარებელმა ახლახანს დააჭირა "Yes"-ს), ირთვება აპლიკაცია
        app = QtWidgets.QApplication(sys.argv)
        form = QtWidgets.QMainWindow()
        ui = Ui_form()
        ui.setupUi(form)
        form.show()
        sys.exit(app.exec_())
    else:
        # თუ ადმინისტრატორი არ იყო და "runas" გაეშვა, ეს ძველი (არა-ადმინისტრატორი) 
        # პროცესი უნდა დაიხუროს, რადგან ახალი (ადმინისტრატორი) პროცესი უკვე გაიხსნა.
        sys.exit(0)