from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem, QHeaderView
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor

class TicketsTab(QWidget):
    """
    Tab that displays a table of support tickets with details and status.
    """
    def __init__(self):
        super().__init__()
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Create table widget
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels([
            'Ticket ID', 'Issue Description', 'Status', 'Assigned To', 'Last Updated'
        ])
        
        # Configure table
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        
        self.table.setSelectionBehavior(self.table.SelectRows)
        self.table.setSelectionMode(self.table.SingleSelection)
        self.table.setAlternatingRowColors(True)
        
        self.main_layout.addWidget(self.table)
        self.setLayout(self.main_layout)
    
    def update_data(self, tickets):
        """
        Update table with ticket data.
        
        Args:
            tickets: List of ticket dictionaries with keys like:
                     'Ticket ID', 'Issue Description', 'Status', 
                     'Assigned To', 'Last Updated'
        """
        self.table.setRowCount(0)
        
        for ticket in tickets:
            row = self.table.rowCount()
            self.table.insertRow(row)
            
            # Ticket ID
            ticket_id = str(ticket.get('Ticket ID', ''))
            id_item = QTableWidgetItem(ticket_id)
            id_item.setFlags(id_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 0, id_item)
            
            # Issue Description
            issue_item = QTableWidgetItem(str(ticket.get('Issue Description', '')))
            issue_item.setFlags(issue_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 1, issue_item)
            
            # Status
            status = str(ticket.get('Status', ''))
            status_item = QTableWidgetItem(status)
            status_item.setFlags(status_item.flags() & ~Qt.ItemIsEditable)
            
            # Color code based on status
            if status.lower() == 'open':
                status_item.setBackground(QColor(255, 192, 203))  # Light red
            elif status.lower() == 'in progress':
                status_item.setBackground(QColor(255, 255, 153))  # Light yellow
            elif status.lower() == 'resolved':
                status_item.setBackground(QColor(144, 238, 144))  # Light green
            
            self.table.setItem(row, 2, status_item)
            
            # Assigned To
            assignee_item = QTableWidgetItem(str(ticket.get('Assigned To', '')))
            assignee_item.setFlags(assignee_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 3, assignee_item)
            
            # Last Updated
            last_updated_item = QTableWidgetItem(str(ticket.get('Last Updated', '')))
            last_updated_item.setFlags(last_updated_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 4, last_updated_item)
