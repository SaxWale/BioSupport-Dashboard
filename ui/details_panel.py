from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton,
    QComboBox, QTextEdit, QFrame, QHBoxLayout
)
from PyQt5.QtCore import Qt

class DetailsPanel(QWidget):
    """
    Slide‑in/out panel on the right that shows either client or ticket
    information depending on current selection.
    """
    def __init__(self):
        super().__init__()
        self.setFixedWidth(300)
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(5,5,5,5)
        # Client view
        self.client_widget = QWidget()
        cl = QVBoxLayout(self.client_widget)
        self.client_name = QLabel()
        self.client_addr = QLabel()
        self.client_notes = QTextEdit()
        self.client_notes.setReadOnly(True)
        cl.addWidget(QLabel('<b>Client Info</b>'))
        cl.addWidget(self.client_name)
        cl.addWidget(self.client_addr)
        cl.addWidget(self.client_notes)
        # Ticket view
        self.ticket_widget = QWidget()
        tl = QVBoxLayout(self.ticket_widget)
        self.ticket_id = QLabel()
        self.ticket_issue = QTextEdit()
        self.ticket_issue.setReadOnly(True)
        self.ticket_status = QLabel()
        self.ticket_assignee = QComboBox()
        self.ticket_assignee.addItems(['','Alice','Bob','Charlie'])
        self.ticket_last = QLabel()
        tl.addWidget(QLabel('<b>Ticket Details</b>'))
        tl.addWidget(self.ticket_id)
        tl.addWidget(self.ticket_issue)
        tl.addWidget(self.ticket_status)
        tl.addWidget(QLabel('Assigned To:'))
        tl.addWidget(self.ticket_assignee)
        tl.addWidget(self.ticket_last)
        # common buttons
        self.resolve_btn = QPushButton('Mark Resolved')
        self.main_layout.addWidget(self.client_widget)
        self.main_layout.addWidget(self.ticket_widget)
        self.main_layout.addStretch()
        self.main_layout.addWidget(self.resolve_btn)
        self.clear()

    def clear(self):
        self.client_widget.hide()
        self.ticket_widget.hide()
        self.resolve_btn.hide()

    def show_client(self, client):
        self.clear()
        self.client_widget.show()
        self.client_name.setText(f"Name: {client.get('Account Name','')}")
        self.client_addr.setText(f"Server: {client.get('Server Address','')}")
        self.client_notes.setPlainText(client.get('Notes',''))
        self.resolve_btn.hide()

    def show_ticket(self, ticket):
        self.clear()
        self.ticket_widget.show()
        self.ticket_id.setText(f"Ticket: {ticket.get('Ticket ID','')}")
        self.ticket_issue.setPlainText(ticket.get('Issue Description',''))
        self.ticket_status.setText(f"Status: {ticket.get('Status','')}")
        assignee = ticket.get('Assigned To','')
        idx = self.ticket_assignee.findText(assignee)
        if idx != -1:
            self.ticket_assignee.setCurrentIndex(idx)
        else:
            self.ticket_assignee.setCurrentIndex(0)
        self.ticket_last.setText(f"Last Updated: {ticket.get('Last Updated','')}")
        self.resolve_btn.show()