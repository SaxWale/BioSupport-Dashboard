import os
import sys
import re
import logging
import importlib.util
import pkgutil as _pkgutil
import time
import csv

# Compatibility shim
if not hasattr(_pkgutil, 'get_loader'):
    def _get_loader(name):
        try:
            spec = importlib.util.find_spec(name)
        except Exception:
            return None
        return getattr(spec, 'loader', None) if spec else None
    _pkgutil.get_loader = _get_loader

from flask import Flask, render_template, request, redirect, url_for, session, flash, make_response
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from werkzeug.security import generate_password_hash, check_password_hash
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, DateTimeField, SelectField
from wtforms.validators import DataRequired, Optional
from io import TextIOWrapper
from werkzeug.utils import secure_filename

# optional dependency – may not be present in all environments,
# import it defensively so static analysis doesn’t flag an error.
try:
    # cryptography is optional; suppress static‑analysis errors if it’s missing
    from cryptography.fernet import Fernet  # type: ignore[import]
except ImportError:  # pragma: no cover
    Fernet = None
    logging.warning('cryptography library not available; '
                    'encryption will be disabled')
from dotenv import load_dotenv
from functools import wraps
from datetime import datetime, timedelta


try:
    from PyQt5.QtWidgets import QApplication, QMessageBox, QMainWindow, QListWidget, \
        QStackedWidget, QStatusBar, QLabel, QHBoxLayout, QWidget  # type: ignore[import]
    from PyQt5.QtCore import Qt, QThread, pyqtSignal  # type: ignore[import]
    PYQT_AVAILABLE = True
except ImportError:  # pragma: no cover
    PYQT_AVAILABLE = False
    logging.warning('PyQt5 not installed; desktop dashboard will be disabled')

from animations import flash_row, slide_widget, pulse_widget
from ui.clients_tab import ClientsTab
from ui.tickets_tab import TicketsTab
from ui.log_tab import LogTab
from ui.details_panel import DetailsPanel

LOGFILE = 'actions.log'

# Load environment variables
load_dotenv()

# Initialize Flask App
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-key-change-this')
app.config['SESSION_COOKIE_SECURE'] = os.getenv('SESSION_COOKIE_SECURE', 'False').lower() == 'true'
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(minutes=int(os.getenv('SESSION_TIMEOUT_MINUTES', '30')))

# Initialize Security Extensions
csrf = CSRFProtect(app)
limiter = Limiter(app=app, key_func=get_remote_address, default_limits=["200 per day", "50 per hour"])

# Ensure logs directory exists
os.makedirs('logs', exist_ok=True)

# Configure Logging
logging.basicConfig(
    filename='logs/app_security.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create local data directory if it doesn't exist
data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
os.makedirs(data_dir, exist_ok=True)

# Encryption Helper for sensitive fields
class CredentialEncryption:
    def __init__(self):
        key = os.getenv('ENCRYPTION_KEY', '').encode()
        # if we don't have a key or cryptography isn't installed, disable
        # the cipher suite rather than raising on import/use.
        if not key or key == b'your-encryption-key-here' or Fernet is None:
            self.cipher_suite = None
        else:
            try:
                self.cipher_suite = Fernet(key)
            except Exception:
                self.cipher_suite = None
    
    def encrypt(self, text):
        if not text or not self.cipher_suite:
            return text
        try:
            return self.cipher_suite.encrypt(text.encode()).decode()
        except Exception:
            return text
    
    def decrypt(self, encrypted_text):
        if not encrypted_text or not self.cipher_suite:
            return encrypted_text
        try:
            return self.cipher_suite.decrypt(encrypted_text.encode()).decode()
        except Exception:
            return encrypted_text

encryptor = CredentialEncryption()

# Input Validation Helper
class InputValidator:
    @staticmethod
    def validate_username(username):
        if not username or len(username) < 3 or len(username) > 80:
            return False, "Username must be between 3 and 80 characters"
        if not re.match(r'^[a-zA-Z0-9_-]+$', username):
            return False, "Username can only contain letters, numbers, underscores, and hyphens"
        return True, ""
    
    @staticmethod
    def validate_email(email):
        if not email or len(email) > 120:
            return False, "Invalid email address"
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(pattern, email):
            return False, "Invalid email format"
        return True, ""
    
    @staticmethod
    def validate_password(password):
        if not password or len(password) < 8:
            return False, "Password must be at least 8 characters long"
        if not re.search(r'[A-Z]', password):
            return False, "Password must contain at least one uppercase letter"
        if not re.search(r'[a-z]', password):
            return False, "Password must contain at least one lowercase letter"
        if not re.search(r'[0-9]', password):
            return False, "Password must contain at least one number"
        if not re.search(r'[!@#$%^&*()_+\-=\[\]{}|;:,.<>?]', password):
            return False, "Password must contain at least one special character"
        return True, ""
    
    @staticmethod
    def sanitize_input(text, max_length=255):
        if not text:
            return ""
        text = str(text).strip()
        text = re.sub(r'[<>"\']', '', text)
        return text[:max_length]

# Local SQLite database path
database_path = os.path.join(data_dir, 'biosupport.db')
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{database_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize Database
db = SQLAlchemy(app)

# Audit Log Model
class AuditLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    action = db.Column(db.String(255), nullable=False)
    resource = db.Column(db.String(255), nullable=False)
    resource_id = db.Column(db.Integer, nullable=True)
    details = db.Column(db.Text)
    ip_address = db.Column(db.String(45))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref=db.backref('audit_logs', lazy=True))

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='user')  # 'admin' or 'user'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, nullable=True)
    failed_login_attempts = db.Column(db.Integer, default=0)
    locked_until = db.Column(db.DateTime, nullable=True)
    
    def set_password(self, password):
        self.password = generate_password_hash(password, method='pbkdf2:sha256', salt_length=16)
    
    def check_password(self, password):
        return check_password_hash(self.password, password)
    
    def is_locked(self):
        if self.locked_until and self.locked_until > datetime.utcnow():
            return True
        return False
    
    def record_failed_login(self):
        self.failed_login_attempts += 1
        if self.failed_login_attempts >= int(os.getenv('MAX_LOGIN_ATTEMPTS', '5')):
            self.locked_until = datetime.utcnow() + timedelta(minutes=int(os.getenv('LOGIN_ATTEMPT_WINDOW_MINUTES', '15')))
        db.session.commit()
    
    def reset_login_attempts(self):
        self.failed_login_attempts = 0
        self.locked_until = None
        db.session.commit()

class Information(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    creator = db.relationship('User', backref=db.backref('information_entries', lazy=True))

class BIostarAccount(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    account = db.Column(db.String(120), nullable=False)
    access = db.Column(db.String(255))
    backup_setup = db.Column(db.Text)
    remote_connection_details = db.Column(db.Text)
    server_address = db.Column(db.String(255))
    username = db.Column(db.String(120))
    password = db.Column(db.String(255))
    root_pwd = db.Column(db.String(255))
    notes = db.Column(db.Text)
    contact_person = db.Column(db.String(120))
    devices = db.Column(db.Text)
    biostar_version = db.Column(db.String(50))
    integration_version = db.Column(db.String(50))
    issues = db.Column(db.Text)
    installer_of_firmware = db.Column(db.String(120))
    port_available = db.Column(db.String(50))
    license_code = db.Column(db.String(255))
    device_user_id = db.Column(db.String(120))
    device_user_pwd = db.Column(db.String(255))
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    creator = db.relationship('User', backref=db.backref('biostar_accounts', lazy=True))

class ZKBiosecurityAccount(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    account = db.Column(db.String(120), nullable=False)
    access = db.Column(db.String(255))
    backup_setup = db.Column(db.Text)
    remote_connection_details = db.Column(db.Text)
    server_address = db.Column(db.String(255))
    username = db.Column(db.String(120))
    password = db.Column(db.String(255))
    root_pwd = db.Column(db.String(255))
    notes = db.Column(db.Text)
    contact_person = db.Column(db.String(120))
    devices = db.Column(db.Text)
    version = db.Column(db.String(50))
    integration_version = db.Column(db.String(50))
    issues = db.Column(db.Text)
    installer_of_firmware = db.Column(db.String(120))
    port_available = db.Column(db.String(50))
    license_code = db.Column(db.String(255))
    device_user_id = db.Column(db.String(120))
    device_user_pwd = db.Column(db.String(255))
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    creator = db.relationship('User', backref=db.backref('zk_biosecurity_accounts', lazy=True))

class HIKvisionAccount(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    account = db.Column(db.String(120), nullable=False)
    access = db.Column(db.String(255))
    backup_setup = db.Column(db.Text)
    remote_connection_details = db.Column(db.Text)
    server_address = db.Column(db.String(255))
    username = db.Column(db.String(120))
    password = db.Column(db.String(255))
    root_pwd = db.Column(db.String(255))
    notes = db.Column(db.Text)
    contact_person = db.Column(db.String(120))
    devices = db.Column(db.Text)
    version = db.Column(db.String(50))
    integration_version = db.Column(db.String(50))
    issues = db.Column(db.Text)
    installer_of_firmware = db.Column(db.String(120))
    port_available = db.Column(db.String(50))
    license_code = db.Column(db.String(255))
    device_user_id = db.Column(db.String(120))
    device_user_pwd = db.Column(db.String(255))
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    creator = db.relationship('User', backref=db.backref('hikvision_accounts', lazy=True))

class ZKCVAccount(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    account = db.Column(db.String(120), nullable=False)
    access = db.Column(db.String(255))
    backup_setup = db.Column(db.Text)
    remote_connection_details = db.Column(db.Text)
    server_address = db.Column(db.String(255))
    username = db.Column(db.String(120))
    password = db.Column(db.String(255))
    root_pwd = db.Column(db.String(255))
    notes = db.Column(db.Text)
    contact_person = db.Column(db.String(120))
    devices = db.Column(db.Text)
    version = db.Column(db.String(50))
    integration_version = db.Column(db.String(50))
    issues = db.Column(db.Text)
    installer_of_firmware = db.Column(db.String(120))
    port_available = db.Column(db.String(50))
    license_code = db.Column(db.String(255))
    device_user_id = db.Column(db.String(120))
    device_user_pwd = db.Column(db.String(255))
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    creator = db.relationship('User', backref=db.backref('zk_cv_accounts', lazy=True))

class ClientForm(FlaskForm):
    account_id = StringField('Account ID', validators=[DataRequired()])
    account_name = StringField('Account Name', validators=[DataRequired()])
    server_address = StringField('Server Address')
    remote_connection_details = TextAreaField('Remote Details')
    notes = TextAreaField('Notes')
    warranty_start = DateTimeField('Warranty Start', format='%Y-%m-%d', validators=[Optional()])
    warranty_end = DateTimeField('Warranty End', format='%Y-%m-%d', validators=[Optional()])
    warranty_type = StringField('Warranty Type')
    maintenance_contract = StringField('Maintenance Contract')

class TicketForm(FlaskForm):
    ticket_id = StringField('Ticket ID', validators=[DataRequired()])
    account_id = StringField('Account ID', validators=[DataRequired()])
    issue_description = TextAreaField('Issue Description', validators=[DataRequired()])
    status = SelectField('Status', choices=[('Open','Open'),('In Progress','In Progress'),('Resolved','Resolved')])
    assigned_to = StringField('Assigned To')

# Decorators for access control
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in first.', 'danger')
            return redirect(url_for('login'))
        
        user = User.query.get(session['user_id'])
        if not user:
            session.clear()
            flash('Session expired. Please log in again.', 'danger')
            return redirect(url_for('login'))
        
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in first.', 'danger')
            return redirect(url_for('login'))
        
        user = User.query.get(session['user_id'])
        if not user:
            session.clear()
            flash('Session expired. Please log in again.', 'danger')
            return redirect(url_for('login'))
        
        if user.role != 'admin':
            flash('You do not have permission to access this resource.', 'danger')
            return redirect(url_for('dashboard'))
        
        return f(*args, **kwargs)
    return decorated_function

def log_audit(action, resource, resource_id=None, ip_address=None, user_id=None):
    """Log audit trail for security and compliance"""
    log_entry = AuditLog(
        user_id=user_id,
        action=action,
        resource=resource,
        resource_id=resource_id,
        ip_address=ip_address or get_remote_address()
    )
    db.session.add(log_entry)
    db.session.commit()
    logger.info(f"{action} - {resource} - User: {user_id} - IP: {ip_address}")

# Client and Ticket models for dashboard functionality
class Client(db.Model):
    """Client account model for biosupport dashboard"""
    __tablename__ = 'client'
    
    id = db.Column(db.Integer, primary_key=True)
    account_id = db.Column(db.String(120), unique=True, nullable=False)
    account_name = db.Column(db.String(255), nullable=False)
    server_address = db.Column(db.String(255))
    remote_connection_details = db.Column(db.Text)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    warranty_start = db.Column(db.DateTime, nullable=True)
    warranty_end = db.Column(db.DateTime, nullable=True)
    warranty_type = db.Column(db.String(100), nullable=True)   # e.g., "No SLA Warranty", "Free Carry-in Warranty", "48h Warranty"
    maintenance_contract = db.Column(db.String(100), nullable=True)  # e.g., "Active", "Expired"
    
    def to_dict(self):
        """Convert to dictionary for display"""
        return {
            'Account ID': self.account_id,
            'Account Name': self.account_name,
            'Server Address': self.server_address or '',
            'Notes': self.notes or '',
            'server_address': self.server_address or '',
        }


class Ticket(db.Model):
    """Support ticket model for biosupport dashboard"""
    __tablename__ = 'ticket'
    
    id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(db.String(50), unique=True, nullable=False)
    account_id = db.Column(db.String(120), nullable=False)
    issue_description = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(50), default='Open')
    assigned_to = db.Column(db.String(120), default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """Convert to dictionary for display"""
        return {
            'Ticket ID': self.ticket_id,
            'Account ID': self.account_id,
            'Issue Description': self.issue_description,
            'Status': self.status,
            'Assigned To': self.assigned_to,
            'Last Updated': self.updated_at.strftime('%Y-%m-%d %H:%M:%S') if self.updated_at else '',
        }

# Import SheetsClient and register models
from sheets_client import SheetsClient, set_models
set_models(Client, Ticket)

# worker thread that polls the SheetsClient on a timer
class PollThread(QThread):
    data_updated = pyqtSignal(list, list)
    ping_result = pyqtSignal(str, bool)
    error = pyqtSignal(str)

    def __init__(self, sheets_client, ping_func, interval=30):
        super().__init__()
        self.sheets = sheets_client
        self.ping = ping_func
        self.interval = interval
        self._running = True

    def run(self):
        while self._running:
            try:
                clients, tickets = self.sheets.fetch_data()
                self.data_updated.emit(clients, tickets)
                for c in clients:
                    aid = c.get('Account ID')
                    if aid is not None:
                        try:
                            reachable = bool(self.ping(c.get('server_address', '')))
                        except Exception:
                            reachable = False
                        self.ping_result.emit(str(aid), reachable)
            except Exception as e:
                self.error.emit(str(e))
            # sleep in milliseconds
            self.msleep(self.interval * 1000)

    def stop(self):
        self._running = False
        self.wait()

# PyQt5 Dashboard Main Window
class DashboardWindow(QMainWindow):
    """
    Main dashboard window for admin users to manage clients and tickets
    from local database in real-time.
    """
    def __init__(self, sheets_client):
        super().__init__()
        self.sheets = sheets_client
        self.setWindowTitle('BioSupport Admin Dashboard')
        self.resize(1200, 700)
        self.status_bar = self.statusBar()
        self.status_label = QLabel('Disconnected')
        self.status_bar.addPermanentWidget(self.status_label)

        # Sidebar navigation
        self.sidebar = QListWidget()
        self.sidebar.insertItem(0, 'Clients')
        self.sidebar.insertItem(1, 'Tickets')
        self.sidebar.insertItem(2, 'Activity Log')
        self.sidebar.currentRowChanged.connect(self._switch_tab)

        # Central stacked widget for tab content
        self.stack = QStackedWidget()
        self.clients_tab = ClientsTab()
        self.tickets_tab = TicketsTab()
        self.log_tab = LogTab(LOGFILE)
        self.stack.addWidget(self.clients_tab)
        self.stack.addWidget(self.tickets_tab)
        self.stack.addWidget(self.log_tab)

        # Details panel (slides in from right)
        self.details = DetailsPanel()
        self.details.hide()
        self.details.resolve_btn.clicked.connect(self._mark_resolved)
        self.details.ticket_assignee.currentTextChanged.connect(self._reassign_ticket)

        # Main layout
        central = QWidget()
        hbox = QHBoxLayout(central)
        hbox.addWidget(self.sidebar, 0)
        hbox.addWidget(self.stack, 1)
        hbox.addWidget(self.details, 0)
        self.setCentralWidget(central)

        # State
        self.clients = []
        self.tickets = []
        self.status_map = {}
        self.current_ticket_id = None

        # Selection handling
        self.clients_tab.table.cellClicked.connect(self._client_selected)
        self.tickets_tab.table.cellClicked.connect(self._ticket_selected)

    def handle_data_update(self, clients, tickets):
        self.status_label.setText('Connected')
        self.clients = clients
        self.tickets = tickets
        self.clients_tab.update_data(clients, self.status_map)
        self.tickets_tab.update_data(tickets)
        for row in range(min(self.clients_tab.table.rowCount(), 10)):
            flash_row(self.clients_tab.table, row, duration=500)
        for row in range(min(self.tickets_tab.table.rowCount(), 10)):
            flash_row(self.tickets_tab.table, row, duration=500)
        pulse_widget(self.status_label, duration=300)

    def handle_ping_result(self, account_id, reachable):
        self.status_map[str(account_id)] = reachable
        if self.clients:
            self.clients_tab.update_data(self.clients, self.status_map)

    def handle_error(self, message):
        self.status_label.setText('Error')
        logger.warning(f"Polling error: {message}")

    def _switch_tab(self, index):
        self.stack.setCurrentIndex(index)
        self.details.hide()

    def _client_selected(self, row, column):
        if row < 0 or row >= len(self.clients):
            return
        aid = self.clients_tab.table.item(row, 0)
        if not aid:
            return
        aid_text = aid.text()
        for c in self.clients:
            if str(c.get('Account ID', '')) == aid_text:
                self.details.show()
                self.details.show_client(c)
                break

    def _ticket_selected(self, row, column):
        if row < 0 or row >= len(self.tickets):
            return
        tid = self.tickets_tab.table.item(row, 0)
        if not tid:
            return
        tid_text = tid.text()
        for t in self.tickets:
            if str(t.get('Ticket ID', '')) == tid_text:
                self.current_ticket_id = tid_text
                self.details.show()
                self.details.show_ticket(t)
                break

    def _reassign_ticket(self, assignee):
        if not self.details.ticket_widget.isVisible() or not self.current_ticket_id:
            return
        if not assignee:
            return
        try:
            self.sheets.update_ticket(self.current_ticket_id, {
                'Assigned To': assignee,
                'Last Updated': datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
            })
            self._log_action(f'{assignee} assigned to ticket #{self.current_ticket_id}')
        except Exception as e:
            logger.error(f"Failed to reassign ticket: {e}")
            QMessageBox.warning(self, 'Error', f'Could not update ticket: {e}')

    def _mark_resolved(self):
        if not self.details.ticket_widget.isVisible() or not self.current_ticket_id:
            return
        try:
            self.sheets.update_ticket(self.current_ticket_id, {
                'Status': 'Resolved',
                'Last Updated': datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
            })
            self._log_action(f'Ticket #{self.current_ticket_id} marked resolved')
        except Exception as e:
            logger.error(f"Failed to mark ticket resolved: {e}")
            QMessageBox.warning(self, 'Error', f'Could not update ticket: {e}')

    def _log_action(self, text):
        try:
            with open(LOGFILE, 'a', encoding='utf-8') as f:
                f.write(f'{datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")} - {text}\n')
            self.log_tab.reload()
        except Exception as e:
            logger.error(f"Failed to write action log: {e}")

# Flask Routes
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
@limiter.limit("5 per minute")
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if not username or not password:
            flash('Username and password are required.', 'danger')
            return redirect(url_for('login'))
        
        user = User.query.filter_by(username=username).first()
        
        if not user:
            flash('Invalid username or password.', 'danger')
            return redirect(url_for('login'))
        
        if user.is_locked():
            flash('Account is locked. Please try again later.', 'danger')
            return redirect(url_for('login'))
        
        if not user.check_password(password):
            user.record_failed_login()
            flash('Invalid username or password.', 'danger')
            return redirect(url_for('login'))
        
        user.reset_login_attempts()
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        session['user_id'] = user.id
        session.permanent = True
        log_audit('LOGIN', 'User', user.id, user_id=user.id)
        flash(f'Welcome, {user.username}!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('login.html')

@app.route('/dashboard')
@login_required
def dashboard():
    user = User.query.get(session['user_id'])
    if user.role == 'admin':
        return render_template('admin_dashboard.html', user=user)
    else:
        return render_template('user_dashboard.html', user=user)

@app.route('/add-information', methods=['GET', 'POST'])
@admin_required
def add_information():
    if request.method == 'POST':
        title = InputValidator.sanitize_input(request.form.get('title'))
        description = InputValidator.sanitize_input(request.form.get('description'), 2000)
        category = request.form.get('category')
        
        if not title or not description or not category:
            flash('All fields are required.', 'danger')
            return redirect(url_for('add_information'))
        
        info = Information(
            title=title,
            description=description,
            category=category,
            created_by=session['user_id']
        )
        db.session.add(info)
        db.session.commit()
        log_audit('ADD_INFORMATION', 'Information', info.id, user_id=session['user_id'])
        flash('Information added successfully.', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('add_information.html')

@app.route('/launch-dashboard')
@login_required
@admin_required
def launch_dashboard():
    """
    Launch the PyQt5 admin dashboard.
    """
    return render_template('launch_dashboard.html')

@app.route('/clients/new', methods=['GET', 'POST'])
@admin_required
def new_client():
    form = ClientForm()
    if form.validate_on_submit():
        client = Client(
            account_id=form.account_id.data,
            account_name=form.account_name.data,
            server_address=form.server_address.data,
            remote_connection_details=form.remote_connection_details.data,
            notes=form.notes.data,
            warranty_start=form.warranty_start.data,
            warranty_end=form.warranty_end.data,
            warranty_type=form.warranty_type.data,
            maintenance_contract=form.maintenance_contract.data
        )
        db.session.add(client)
        db.session.commit()
        flash('Client created successfully', 'success')
        return redirect(url_for('manage_clients'))
    return render_template('new_client.html', form=form)

@app.route('/tickets/new', methods=['GET', 'POST'])
@admin_required
def new_ticket():
    form = TicketForm()
    if form.validate_on_submit():
        ticket = Ticket(
            ticket_id=form.ticket_id.data,
            account_id=form.account_id.data,
            issue_description=form.issue_description.data,
            status=form.status.data,
            assigned_to=form.assigned_to.data
        )
        db.session.add(ticket)
        db.session.commit()
        flash('Ticket created successfully', 'success')
        return redirect(url_for('manage_tickets'))
    return render_template('new_ticket.html', form=form)

@app.route('/clients/template')
@admin_required
def download_client_template():
    # Define the columns we expect
    columns = [
        'Account ID', 'Account Name', 'Server Address', 'Remote Details', 'Notes',
        'Warranty Start', 'Warranty End', 'Warranty Type', 'Maintenance Contract'
    ]
      # Create a CSV in memory
    output = make_response('')
    output.headers["Content-Disposition"] = "attachment; filename=client_template.csv"
    output.headers["Content-type"] = "text/csv"
    writer = csv.writer(output.stream)
    writer.writerow(columns)
    return output

@app.route('/tickets/template')
@admin_required
def download_ticket_template():
    columns = ['Ticket ID', 'Account ID', 'Issue Description', 'Status', 'Assigned To']
    output = make_response('')
    output.headers["Content-Disposition"] = "attachment; filename=ticket_template.csv"
    output.headers["Content-type"] = "text/csv"
    writer = csv.writer(output.stream)
    writer.writerow(columns)
    return output

@app.route('/clients/upload', methods=['POST'])
@admin_required
def upload_clients():
    if 'file' not in request.files:
        flash('No file selected', 'danger')
        return redirect(url_for('manage_clients'))
    file = request.files['file']
    if file.filename == '':
        flash('Empty file', 'danger')
        return redirect(url_for('manage_clients'))
    if not file.filename.endswith('.csv'):
        flash('Please upload a CSV file', 'danger')
        return redirect(url_for('manage_clients'))

    stream = TextIOWrapper(file.stream, encoding='utf-8')
    reader = csv.DictReader(stream)
    required = ['Account ID', 'Account Name']
    if not all(col in reader.fieldnames for col in required):
        flash(f'CSV must contain columns: {required}', 'danger')
        return redirect(url_for('manage_clients'))

    success = 0
    errors = []
    for row in reader:
        try:
            # Check for duplicate account_id
            if Client.query.filter_by(account_id=row['Account ID']).first():
                errors.append(f"Account ID {row['Account ID']} already exists")
                continue
            client = Client(
                account_id=row['Account ID'],
                account_name=row['Account Name'],
                server_address=row.get('Server Address', ''),
                remote_connection_details=row.get('Remote Details', ''),
                notes=row.get('Notes', ''),
                warranty_start=parse_date(row.get('Warranty Start', '')),
                warranty_end=parse_date(row.get('Warranty End', '')),
                warranty_type=row.get('Warranty Type', ''),
                maintenance_contract=row.get('Maintenance Contract', '')
            )
            db.session.add(client)
            db.session.commit()
            success += 1
        except Exception as e:
            errors.append(f"Row error: {e}")
            db.session.rollback()

    if success:
        flash(f'Successfully imported {success} clients', 'success')
    if errors:
        for err in errors[:10]:
            flash(err, 'warning')
    return redirect(url_for('manage_clients'))

@app.route('/sops')
@login_required
def list_sops():
    sop_dir = os.path.join(app.root_path, 'sops')
    files = []
    if os.path.exists(sop_dir):
        files = [f for f in os.listdir(sop_dir) if os.path.isfile(os.path.join(sop_dir, f))]
    return render_template('sops.html', files=files)

@app.route('/logout')
@login_required
def logout():
    user_id = session['user_id']
    session.clear()
    log_audit('LOGOUT', 'User', user_id, user_id=user_id)
    flash('You have been logged out.', 'success')
    return redirect(url_for('login'))

@app.route('/api/clients', methods=['GET', 'POST'])
@admin_required
def manage_clients():
    """API endpoint to manage clients"""
    if request.method == 'POST':
        account_id = request.form.get('account_id')
        account_name = request.form.get('account_name')
        server_address = request.form.get('server_address', '')
        remote_details = request.form.get('remote_details', '')
        notes = request.form.get('notes', '')
        
        try:
            sheets = SheetsClient(app)
            sheets.create_client(account_id, account_name, server_address, remote_details, notes)
            flash('Client created successfully', 'success')
        except Exception as e:
            flash(f'Error creating client: {e}', 'danger')
        
        return redirect(url_for('manage_clients'))
    
    clients = Client.query.all()
    return render_template('manage_clients.html', clients=clients)

@app.route('/api/tickets', methods=['GET', 'POST'])
@admin_required
def manage_tickets():
    """API endpoint to manage tickets"""
    if request.method == 'POST':
        ticket_id = request.form.get('ticket_id')
        account_id = request.form.get('account_id')
        issue_description = request.form.get('issue_description')
        status = request.form.get('status', 'Open')
        assigned_to = request.form.get('assigned_to', '')
        
        try:
            sheets = SheetsClient(app)
            sheets.create_ticket(ticket_id, account_id, issue_description, status, assigned_to)
            flash('Ticket created successfully', 'success')
        except Exception as e:
            flash(f'Error creating ticket: {e}', 'danger')
        
        return redirect(url_for('manage_tickets'))
    
    tickets = Ticket.query.all()
    
    # Calculate ticket statistics
    open_count = Ticket.query.filter_by(status='Open').count()
    in_progress_count = Ticket.query.filter_by(status='In Progress').count()
    resolved_count = Ticket.query.filter_by(status='Resolved').count()
    
    return render_template('manage_tickets.html', tickets=tickets, open_count=open_count, 
                         in_progress_count=in_progress_count, resolved_count=resolved_count)
# Application entry point
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    
    if len(sys.argv) > 1 and sys.argv[1] == '--dashboard':
        # Launch PyQt5 Dashboard
        sheets = SheetsClient(app)
        qt_app = QApplication([])
        main_window = DashboardWindow(sheets)
        
        # Start polling thread
        poller = PollThread(
            sheets_client=sheets,
            ping_func=__import__('ping3').ping,
            interval=30
        )
        poller.data_updated.connect(main_window.handle_data_update)
        poller.ping_result.connect(main_window.handle_ping_result)
        poller.error.connect(main_window.handle_error)
        poller.start()
        
        main_window.show()
        ret = qt_app.exec_()
        
        poller.stop()
        sys.exit(ret)
    else:
        # Run Flask web app
        app.run(debug=True, host='0.0.0.0', port=5000)