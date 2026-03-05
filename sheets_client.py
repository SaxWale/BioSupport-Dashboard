"""
Sheets Client Module
Provides SheetsClient class to manage data operations with database.

Note: Client and Ticket models are defined in main.py after db initialization.
This module assumes those models exist in the calling module.
"""

from datetime import datetime


# Client and Ticket models are imported from main.py at runtime
Client = None
Ticket = None


def set_models(client_model, ticket_model):
    """
    Register the Client and Ticket models from main.py.
    Called by main.py after models are defined.
    """
    global Client, Ticket
    Client = client_model
    Ticket = ticket_model


class SheetsClient:
    """
    Client for managing sheets data and database operations.
    Handles integration between Flask app and data storage.
    """
    
    def __init__(self, app):
        """
        Initialize SheetsClient with Flask app context.
        
        Args:
            app: Flask application instance
        """
        self.app = app
    
    def fetch_data(self):
        """
        Fetch all clients and tickets from the database.
        
        Returns:
            tuple: (clients_list, tickets_list) where each item is a dict
        """
        try:
            if not Client or not Ticket:
                return [], []
            
            with self.app.app_context():
                clients_models = Client.query.all()
                tickets_models = Ticket.query.all()
                
                # Convert ORM models to dictionaries
                clients = [c.to_dict() for c in clients_models]
                tickets = [t.to_dict() for t in tickets_models]
                
                return clients, tickets
        except Exception as e:
            print(f"Error fetching data: {e}")
            import traceback
            traceback.print_exc()
            return [], []
    
    def create_client(self, account_id, account_name, server_address, 
                     remote_details, notes):
        """
        Create a new client record.
        
        Args:
            account_id: Unique account identifier
            account_name: Name of the account
            server_address: IP or hostname of server
            remote_details: Remote connection details
            notes: Additional notes
        """
        try:
            if not Client:
                raise Exception("Client model not registered")
            
            with self.app.app_context():
                from flask_sqlalchemy import SQLAlchemy
                db = self.app.extensions.get('sqlalchemy')
                
                # Check if client already exists
                existing = Client.query.filter_by(account_id=account_id).first()
                if existing:
                    raise ValueError(f"Client with account_id {account_id} already exists")
                
                # Create new client
                client = Client(
                    account_id=account_id,
                    account_name=account_name,
                    server_address=server_address,
                    remote_connection_details=remote_details,
                    notes=notes
                )
                db.session.add(client)
                db.session.commit()
        except Exception as e:
            raise Exception(f"Failed to create client: {e}")
    
    def create_ticket(self, ticket_id, account_id, issue_description, 
                     status, assigned_to):
        """
        Create a new support ticket.
        
        Args:
            ticket_id: Unique ticket identifier
            account_id: Associated account ID
            issue_description: Description of the issue
            status: Ticket status (Open, In Progress, Resolved)
            assigned_to: Name of person assigned
        """
        try:
            if not Ticket:
                raise Exception("Ticket model not registered")
            
            with self.app.app_context():
                db = self.app.extensions.get('sqlalchemy')
                
                # Check if ticket already exists
                existing = Ticket.query.filter_by(ticket_id=ticket_id).first()
                if existing:
                    raise ValueError(f"Ticket with ticket_id {ticket_id} already exists")
                
                # Create new ticket
                ticket = Ticket(
                    ticket_id=ticket_id,
                    account_id=account_id,
                    issue_description=issue_description,
                    status=status,
                    assigned_to=assigned_to
                )
                db.session.add(ticket)
                db.session.commit()
        except Exception as e:
            raise Exception(f"Failed to create ticket: {e}")
    
    def update_ticket(self, ticket_id, data):
        """
        Update an existing ticket with new data.
        
        Args:
            ticket_id: ID of the ticket to update
            data: Dictionary of fields to update
                  e.g., {'Status': 'Resolved', 'Assigned To': 'John'}
        """
        try:
            if not Ticket:
                raise Exception("Ticket model not registered")
            
            with self.app.app_context():
                db = self.app.extensions.get('sqlalchemy')
                
                ticket = Ticket.query.filter_by(ticket_id=ticket_id).first()
                if not ticket:
                    raise ValueError(f"Ticket {ticket_id} not found")
                
                # Map field names to model attributes
                field_mapping = {
                    'Status': 'status',
                    'Assigned To': 'assigned_to',
                    'Issue Description': 'issue_description',
                }
                
                for field, value in data.items():
                    if field in field_mapping:
                        setattr(ticket, field_mapping[field], value)
                
                # Always update the updated_at timestamp
                ticket.updated_at = datetime.utcnow()
                
                db.session.commit()
        except Exception as e:
            raise Exception(f"Failed to update ticket: {e}")
    
    def get_client(self, account_id):
        """
        Get a single client by account ID.
        
        Args:
            account_id: The account ID to look up
            
        Returns:
            dict: Client data or None if not found
        """
        try:
            if not Client:
                return None
            with self.app.app_context():
                client = Client.query.filter_by(account_id=account_id).first()
                return client.to_dict() if client else None
        except Exception as e:
            print(f"Error getting client: {e}")
        return None
    
    def get_ticket(self, ticket_id):
        """
        Get a single ticket by ticket ID.
        
        Args:
            ticket_id: The ticket ID to look up
            
        Returns:
            dict: Ticket data or None if not found
        """
        try:
            if not Ticket:
                return None
            with self.app.app_context():
                ticket = Ticket.query.filter_by(ticket_id=ticket_id).first()
                return ticket.to_dict() if ticket else None
        except Exception as e:
            print(f"Error getting ticket: {e}")
        return None
