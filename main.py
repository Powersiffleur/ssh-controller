import sys
from PySide6.QtWidgets import QApplication
from ssh_client import SSHClientWrapper
from ui import MainUI

if __name__ == "__main__":
    app = QApplication(sys.argv)

    ssh = SSHClientWrapper()
    window = MainUI(ssh)

    window.show()
    sys.exit(app.exec())