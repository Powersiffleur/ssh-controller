import json
import shutil
import subprocess

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLineEdit, QPushButton,
    QTextEdit, QLabel, QListWidget, QMessageBox, QApplication
)

class MainUI(QWidget):
    def __init__(self, ssh_client):
        super().__init__()

        self.ssh = ssh_client
        self.machines = []

        self.setWindowTitle("SSH Controller")
        self.setMinimumSize(900, 600)

        # ---------------- OUTPUT ----------------
        self.output = QTextEdit()
        self.output.setReadOnly(True)

        # ---------------- INPUT ----------------
        self.ip = QLineEdit()
        self.ip.setPlaceholderText("IP address")

        self.user = QLineEdit()
        self.user.setPlaceholderText("Username")

        self.password = QLineEdit()
        self.password.setPlaceholderText("Password")
        self.password.setEchoMode(QLineEdit.Password)

        self.connect_btn = QPushButton("Connect")
        self.connect_btn.clicked.connect(self.connect_ssh)

        # ---------------- LIST ----------------
        self.machine_list = QListWidget()
        self.machine_list.itemClicked.connect(self.select_machine)

        # ---------------- BUTTONS ----------------
        self.scan_btn = QPushButton("Scan Network")
        self.scan_btn.clicked.connect(self.scan_network)

        self.info_btn = QPushButton("System Info")
        self.info_btn.clicked.connect(self.system_info)

        self.shutdown_btn = QPushButton("Shutdown")
        self.shutdown_btn.clicked.connect(self.shutdown)

        self.reboot_btn = QPushButton("Reboot")
        self.reboot_btn.clicked.connect(self.reboot)

        self.update_btn = QPushButton("Check Updates")
        self.update_btn.clicked.connect(self.check_updates)

        # ---------------- LAYOUT ----------------
        layout = QVBoxLayout()

        layout.addWidget(QLabel("Manual SSH"))
        layout.addWidget(self.ip)
        layout.addWidget(self.user)
        layout.addWidget(self.password)
        layout.addWidget(self.connect_btn)

        layout.addWidget(QLabel("Machines"))
        layout.addWidget(self.machine_list)

        layout.addWidget(self.scan_btn)
        layout.addWidget(self.update_btn)
        layout.addWidget(self.info_btn)
        layout.addWidget(self.shutdown_btn)
        layout.addWidget(self.reboot_btn)

        layout.addWidget(self.output)

        self.setLayout(layout)

        self.load_machines()

    # ---------------- MACHINES ----------------
    def load_machines(self):
        try:
            with open("machines.json", "r") as f:
                self.machines = json.load(f)
        except:
            self.machines = []

        self.machine_list.clear()
        for m in self.machines:
            self.machine_list.addItem(f"{m['ip']} ({m['user']})")

    def save_machines(self):
        with open("machines.json", "w") as f:
            json.dump(self.machines, f, indent=4)

    # ---------------- SSH ----------------
    def connect_ssh(self):
        try:
            ip = self.ip.text()
            user = self.user.text()
            password = self.password.text()

            self.ssh.connect(ip, user, password)

            self.output.append(f"Connected: {ip}")

            self.machines.append({"ip": ip, "user": user})
            self.save_machines()
            self.load_machines()

        except Exception as e:
            self.output.append(str(e))

    def select_machine(self):
        i = self.machine_list.currentRow()
        if i < 0:
            return

        m = self.machines[i]
        self.ip.setText(m["ip"])
        self.user.setText(m["user"])

    # ---------------- SSH ACTIONS ----------------
    def system_info(self):
        self.output.append(self.ssh.system_info())

    def shutdown(self):
        self.output.append(self.ssh.shutdown())

    def reboot(self):
        self.output.append(self.ssh.reboot())

    # ---------------- NETWORK SCAN ----------------
    def scan_network(self):
        if shutil.which("nmap") is None:
            self.output.append("nmap not installed")
            return

        try:
            self.output.append("Scanning network...")

            QApplication.processEvents()

            ip = subprocess.check_output(
                "hostname -I | awk '{print $1}'",
                shell=True
            ).decode().strip()

            base = ".".join(ip.split(".")[:3]) + ".0/24"

            scan = subprocess.check_output(
                f"nmap -sn {base}",
                shell=True
            ).decode()

            found = []

            for line in scan.split("\n"):
                if "Nmap scan report for" in line:
                    found.append(line.split()[-1])

            for ip in found:
                self.machines.append({"ip": ip, "user": "unknown"})

            self.save_machines()
            self.load_machines()

            self.output.append(f"Found {len(found)} devices")

        except Exception as e:
            self.output.append(str(e))

    # ---------------- UPDATE CHECK (FIXED UI FREEZE FEEL) ----------------
    def check_updates(self):
        try:
            self.output.append("Checking updates...")

            QApplication.processEvents()

            result = subprocess.check_output(
                "apt list --upgradable 2>/dev/null",
                shell=True
            ).decode()

            updates = [x for x in result.split("\n") if "/" in x]

            if updates:
                self.output.append(f"{len(updates)} updates available")

                QMessageBox.information(
                    self,
                    "Updates",
                    f"{len(updates)} updates available"
                )
            else:
                self.output.append("System up to date")

        except Exception as e:
            self.output.append(f"Update error: {e}")