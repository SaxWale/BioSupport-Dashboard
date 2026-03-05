from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem, QHeaderView
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor

class ClientsTab(QWidget):
    """
    Tab that displays a table of clients/accounts with their statuses.
    """
    def __init__(self):
        super().__init__()
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Create table widget
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels([
            'Account ID', 'Account Name', 'Server Address', 'Status'
        ])
        
        # Configure table
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        
        self.table.setSelectionBehavior(self.table.SelectRows)
        self.table.setSelectionMode(self.table.SingleSelection)
        self.table.setAlternatingRowColors(True)
        
        self.main_layout.addWidget(self.table)
        self.setLayout(self.main_layout)
    
    def update_data(self, clients, status_map=None):
        """
        Update table with client data.
        
        Args:
            clients: List of client dictionaries with keys like:
                     'Account ID', 'Account Name', 'Server Address', 'Notes'
            status_map: Dictionary mapping account IDs to reachability status (bool)
        """
        if status_map is None:
            status_map = {}
        
        self.table.setRowCount(0)
        
        for client in clients:
            row = self.table.rowCount()
            self.table.insertRow(row)
            
            # Account ID
            account_id = str(client.get('Account ID', ''))
            id_item = QTableWidgetItem(account_id)
            id_item.setFlags(id_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 0, id_item)
            
            # Account Name
            name_item = QTableWidgetItem(str(client.get('Account Name', '')))
            name_item.setFlags(name_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 1, name_item)
            
            # Server Address
            addr_item = QTableWidgetItem(str(client.get('Server Address', '')))
            addr_item.setFlags(addr_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 2, addr_item)
            
            # Status
            is_reachable = status_map.get(account_id, None)
            if is_reachable is None:
                status_text = 'Unknown'
                status_color = None
            elif is_reachable:
                status_text = '✓ Online'
                status_color = QColor(144, 238, 144)  # Light green
            else:
                status_text = '✗ Offline'
                status_color = QColor(255, 192, 203)  # Light red
            
            status_item = QTableWidgetItem(status_text)
            status_item.setFlags(status_item.flags() & ~Qt.ItemIsEditable)
            if status_color:
                status_item.setBackground(status_color)
            self.table.setItem(row, 3, status_item)
