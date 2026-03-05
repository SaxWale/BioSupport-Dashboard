from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QTextEdit
)
from PyQt5.QtCore import Qt
import os

class LogTab(QWidget):
    """
    Tab that displays the activity log file contents.
    Shows timestamped actions in real-time.
    """
    def __init__(self, logfile):
        super().__init__()
        self.logfile = logfile
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(5, 5, 5, 5)
        
        # Create read-only text display
        self.log_display = QTextEdit()
        self.log_display.setReadOnly(True)
        self.log_display.setFont(self.log_display.font())
        
        self.main_layout.addWidget(self.log_display)
        self.setLayout(self.main_layout)
        
        # Load initial logs
        self.reload()
    
    def reload(self):
        """
        Reload and display the log file contents.
        Shows the most recent entries at the bottom (auto-scrolled).
        """
        if not os.path.exists(self.logfile):
            self.log_display.setPlainText("No log file found yet.\n")
            return
        
        try:
            with open(self.logfile, 'r', encoding='utf-8') as f:
                content = f.read()
            self.log_display.setPlainText(content)
            # Scroll to the end to show latest entries
            self.log_display.verticalScrollBar().setValue(
                self.log_display.verticalScrollBar().maximum()
            )
        except Exception as e:
            self.log_display.setPlainText(f"Error reading log file: {e}\n")
