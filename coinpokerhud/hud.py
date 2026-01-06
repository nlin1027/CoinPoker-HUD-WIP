from PySide6 import QtWidgets, QtCore
import sys
import mysql.connector
from dotenv import load_dotenv
import os

load_dotenv()

coinpokerdb = mysql.connector.connect(
    host="localhost",
    user="root",
    password=os.getenv("dbpassword"),
    database="coinpoker"
)

cursor = coinpokerdb.cursor() 

class MainWidget(QtWidgets.QWidget):
    update_text_signal = QtCore.Signal(list)

    def __init__(self):
        super().__init__()
        self.layout = QtWidgets.QVBoxLayout(self)

        self.update_text_signal.connect(self.update_text)
    
    @QtCore.Slot(list)
    def update_text(self, messages):
        while self.layout.count():
            item = self.layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for msg in messages:
            cursor.execute(
                "SELECT user FROM users WHERE user = %s",
                (msg,)
            )
            if cursor.fetchone() is None:
                label = QtWidgets.QLabel(msg + ": no stats")
            else:
                cursor.execute(
                    "SELECT VPIPnumerator, VPIPdenominator, _3BETnumerator, _3BETdenominator, foldTo3BETnumerator, foldTo3BETdenominator FROM users WHERE user = %s",
                    (msg,)
                )
                stats = cursor.fetchall()
                vpip = stats[0][0] / stats[0][1] * 100
                _3bet = stats[0][2] / stats[0][3] * 100
                fold3bet = stats[0][4] / stats[0][5] * 100
                label = QtWidgets.QLabel(f"{msg} -- VPIP {int(vpip)} -- 3bet % {int(_3bet)} -- Fold to 3bet % {int(fold3bet)}")
            self.layout.addWidget(label)

app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
mainWindow = MainWidget()
mainWindow.show()

def run():
    sys.exit(app.exec())