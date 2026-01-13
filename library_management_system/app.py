from flask import Flask, render_template, request, redirect, url_for, session, flash
from datetime import datetime, timedelta
import json
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key_here_change_this'

# Data storage files
DATA_DIR = 'data'
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

USERS_FILE = os.path.join(DATA_DIR, 'users.json')
BOOKS_FILE = os.path.join(DATA_DIR, 'books.json')
MEMBERS_FILE = os.path.join(DATA_DIR, 'members.json')
TRANSACTIONS_FILE = os.path.join(DATA_DIR, 'transactions.json')

# Initialize data files
def init_data():
    # Default users
    if not os.path.exists(USERS_FILE):
        users = {
            'admin': {'password': 'admin123', 'role': 'admin'},
            'user': {'password': 'user123', 'role': 'user'}
        }
        save_json(USERS_FILE, users)
    
    # Default books
    if not os.path.exists(BOOKS_FILE):
        books = {
            'B001': {'serial': 'B001', 'title': 'Python Programming', 'author': 'John Smith', 
                    'category': 'Programming', 'type': 'book', 'available': True},
            'B002': {'serial': 'B002', 'title': 'Data Science Handbook', 'author': 'Jane Doe', 
                    'category': 'Data Science', 'type': 'book', 'available': True},
            'M001': {'serial': 'M001', 'title': 'The Matrix', 'author': 'Wachowski Brothers', 
                    'category': 'Sci-Fi', 'type': 'movie', 'available': True}
        }
        save_json(BOOKS_FILE, books)
    
    # Default members
    if not os.path.exists(MEMBERS_FILE):
        members = {
            'MEM001': {
                'number': 'MEM001',
                'name': 'Rahul Kumar',
                'email': 'rahul@example.com',
                'phone': '9876543210',
                'start_date': datetime.now().strftime('%Y-%m-%d'),
                'duration': 6,
                'status': 'active'
            }
        }
        save_json(MEMBERS_FILE, members)
    
    # Default transactions
    if not os.path.exists(TRANSACTIONS_FILE):
        save_json(TRANSACTIONS_FILE, [])

def load_json(filename):
    try:
        with open(filename, 'r') as f:
            return json.load(f)
    except:
        return {}

def save_json(filename, data):
    with open(filename, 'w') as f:
        json.dump(data, f, indent=4)

init_data()

# Routes
@app.route('/')
def index():
    if 'username' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        users = load_json(USERS_FILE)
        
        if username in users and users[username]['password'] == password:
            session['username'] = username
            session['role'] = users[username]['role']
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html', username=session['username'], role=session['role'])

# Maintenance Routes
@app.route('/maintenance')
def maintenance():
    if 'username' not in session:
        return redirect(url_for('login'))
    if session['role'] != 'admin':
        flash('Access denied. Only admin can access maintenance.', 'error')
        return redirect(url_for('dashboard'))
    return render_template('maintenance.html')

@app.route('/add_book', methods=['GET', 'POST'])
def add_book():
    if 'username' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        serial = request.form.get('serial')
        title = request.form.get('title')
        author = request.form.get('author')
        category = request.form.get('category')
        book_type = request.form.get('type')
        
        if not all([serial, title, author, category, book_type]):
            flash('All fields are mandatory!', 'error')
            return render_template('add_book.html')
        
        books = load_json(BOOKS_FILE)
        
        if serial in books:
            flash('Serial number already exists!', 'error')
            return render_template('add_book.html')
        
        books[serial] = {
            'serial': serial,
            'title': title,
            'author': author,
            'category': category,
            'type': book_type,
            'available': True
        }
        
        save_json(BOOKS_FILE, books)
        flash('Book/Movie added successfully!', 'success')
        return redirect(url_for('maintenance'))
    
    return render_template('add_book.html')

@app.route('/update_book', methods=['GET', 'POST'])
def update_book():
    if 'username' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))
    
    books = load_json(BOOKS_FILE)
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'load':
            serial = request.form.get('serial')
            if serial in books:
                return render_template('update_book.html', book=books[serial])
            else:
                flash('Book not found!', 'error')
                return render_template('update_book.html')
        
        elif action == 'update':
            serial = request.form.get('serial')
            title = request.form.get('title')
            author = request.form.get('author')
            category = request.form.get('category')
            book_type = request.form.get('type')
            
            if not all([serial, title, author, category, book_type]):
                flash('All fields are mandatory!', 'error')
                return render_template('update_book.html')
            
            if serial in books:
                books[serial].update({
                    'title': title,
                    'author': author,
                    'category': category,
                    'type': book_type
                })
                save_json(BOOKS_FILE, books)
                flash('Book/Movie updated successfully!', 'success')
                return redirect(url_for('maintenance'))
            else:
                flash('Book not found!', 'error')
    
    return render_template('update_book.html')

@app.route('/add_membership', methods=['GET', 'POST'])
def add_membership():
    if 'username' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        duration = request.form.get('duration')
        
        if not all([name, email, phone, duration]):
            flash('All fields are mandatory!', 'error')
            return render_template('add_membership.html')
        
        members = load_json(MEMBERS_FILE)
        
        # Generate membership number
        mem_num = f"MEM{str(len(members) + 1).zfill(3)}"
        
        members[mem_num] = {
            'number': mem_num,
            'name': name,
            'email': email,
            'phone': phone,
            'start_date': datetime.now().strftime('%Y-%m-%d'),
            'duration': int(duration),
            'status': 'active'
        }
        
        save_json(MEMBERS_FILE, members)
        flash(f'Membership added successfully! Membership Number: {mem_num}', 'success')
        return redirect(url_for('maintenance'))
    
    return render_template('add_membership.html')

@app.route('/update_membership', methods=['GET', 'POST'])
def update_membership():
    if 'username' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))
    
    members = load_json(MEMBERS_FILE)
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'load':
            mem_num = request.form.get('member_number')
            if mem_num in members:
                return render_template('update_membership.html', member=members[mem_num])
            else:
                flash('Member not found!', 'error')
                return render_template('update_membership.html')
        
        elif action == 'extend':
            mem_num = request.form.get('member_number')
            extension = int(request.form.get('extension', 6))
            
            if mem_num in members:
                members[mem_num]['duration'] += extension
                save_json(MEMBERS_FILE, members)
                flash('Membership extended successfully!', 'success')
                return redirect(url_for('maintenance'))
        
        elif action == 'cancel':
            mem_num = request.form.get('member_number')
            if mem_num in members:
                members[mem_num]['status'] = 'cancelled'
                save_json(MEMBERS_FILE, members)
                flash('Membership cancelled!', 'success')
                return redirect(url_for('maintenance'))
    
    return render_template('update_membership.html')

@app.route('/user_management', methods=['GET', 'POST'])
def user_management():
    if 'username' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))
    
    users = load_json(USERS_FILE)
    
    if request.method == 'POST':
        user_type = request.form.get('user_type')
        username = request.form.get('username')
        password = request.form.get('password')
        role = request.form.get('role')
        
        if not username:
            flash('Username is mandatory!', 'error')
            return render_template('user_management.html', users=users)
        
        if user_type == 'new':
            if not password or not role:
                flash('Password and role are mandatory for new user!', 'error')
                return render_template('user_management.html', users=users)
            
            if username in users:
                flash('Username already exists!', 'error')
                return render_template('user_management.html', users=users)
            
            users[username] = {'password': password, 'role': role}
            save_json(USERS_FILE, users)
            flash('User created successfully!', 'success')
        
        elif user_type == 'existing':
            if username not in users:
                flash('User not found!', 'error')
                return render_template('user_management.html', users=users)
            
            if password:
                users[username]['password'] = password
            if role:
                users[username]['role'] = role
            
            save_json(USERS_FILE, users)
            flash('User updated successfully!', 'success')
        
        return redirect(url_for('maintenance'))
    
    return render_template('user_management.html', users=users)

# Transaction Routes
@app.route('/transactions')
def transactions():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('transactions.html')

@app.route('/book_available', methods=['GET', 'POST'])
def book_available():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    books = load_json(BOOKS_FILE)
    results = []
    
    if request.method == 'POST':
        search_title = request.form.get('title', '').lower()
        search_author = request.form.get('author', '').lower()
        search_category = request.form.get('category', '').lower()
        
        if not any([search_title, search_author, search_category]):
            flash('Please fill at least one search field!', 'error')
            return render_template('book_available.html', results=results)
        
        for serial, book in books.items():
            if book['available']:
                match = False
                if search_title and search_title in book['title'].lower():
                    match = True
                if search_author and search_author in book['author'].lower():
                    match = True
                if search_category and search_category in book['category'].lower():
                    match = True
                
                if match:
                    results.append(book)
    
    return render_template('book_available.html', results=results)

@app.route('/issue_book', methods=['GET', 'POST'])
def issue_book():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    books = load_json(BOOKS_FILE)
    members = load_json(MEMBERS_FILE)
    
    if request.method == 'POST':
        serial = request.form.get('serial')
        member_num = request.form.get('member_number')
        issue_date = request.form.get('issue_date')
        return_date = request.form.get('return_date')
        remarks = request.form.get('remarks', '')
        
        if not all([serial, member_num, issue_date, return_date]):
            flash('All fields except remarks are mandatory!', 'error')
            return render_template('issue_book.html', books=books, members=members)
        
        # Validate dates
        issue_dt = datetime.strptime(issue_date, '%Y-%m-%d')
        return_dt = datetime.strptime(return_date, '%Y-%m-%d')
        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        
        if issue_dt < today:
            flash('Issue date cannot be earlier than today!', 'error')
            return render_template('issue_book.html', books=books, members=members)
        
        if (return_dt - issue_dt).days > 15:
            flash('Return date cannot be more than 15 days from issue date!', 'error')
            return render_template('issue_book.html', books=books, members=members)
        
        # Check book availability
        if serial not in books or not books[serial]['available']:
            flash('Book is not available!', 'error')
            return render_template('issue_book.html', books=books, members=members)
        
        # Check member validity
        if member_num not in members or members[member_num]['status'] != 'active':
            flash('Invalid or inactive membership!', 'error')
            return render_template('issue_book.html', books=books, members=members)
        
        # Issue book
        books[serial]['available'] = False
        save_json(BOOKS_FILE, books)
        
        # Record transaction
        transactions = load_json(TRANSACTIONS_FILE)
        transaction = {
            'id': len(transactions) + 1,
            'serial': serial,
            'title': books[serial]['title'],
            'author': books[serial]['author'],
            'member_number': member_num,
            'member_name': members[member_num]['name'],
            'issue_date': issue_date,
            'return_date': return_date,
            'actual_return_date': None,
            'remarks': remarks,
            'status': 'issued'
        }
        transactions.append(transaction)
        save_json(TRANSACTIONS_FILE, transactions)
        
        flash('Book issued successfully!', 'success')
        return redirect(url_for('transactions'))
    
    return render_template('issue_book.html', books=books, members=members)

@app.route('/return_book', methods=['GET', 'POST'])
def return_book():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    books = load_json(BOOKS_FILE)
    transactions = load_json(TRANSACTIONS_FILE)
    
    # Get issued books
    issued_books = [t for t in transactions if t['status'] == 'issued']
    
    if request.method == 'POST':
        transaction_id = int(request.form.get('transaction_id'))
        actual_return_date = request.form.get('actual_return_date')
        
        if not actual_return_date:
            flash('Actual return date is required!', 'error')
            return render_template('return_book.html', issued_books=issued_books)
        
        # Find transaction
        transaction = None
        for t in transactions:
            if t['id'] == transaction_id:
                transaction = t
                break
        
        if not transaction:
            flash('Transaction not found!', 'error')
            return render_template('return_book.html', issued_books=issued_books)
        
        # Calculate fine
        expected_return = datetime.strptime(transaction['return_date'], '%Y-%m-%d')
        actual_return = datetime.strptime(actual_return_date, '%Y-%m-%d')
        days_late = (actual_return - expected_return).days
        
        fine = max(0, days_late * 10)  # Rs 10 per day late
        
        # Store in session for fine payment page
        session['return_transaction'] = {
            'transaction_id': transaction_id,
            'actual_return_date': actual_return_date,
            'fine': fine
        }
        
        return redirect(url_for('pay_fine'))
    
    return render_template('return_book.html', issued_books=issued_books)

@app.route('/pay_fine', methods=['GET', 'POST'])
def pay_fine():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    if 'return_transaction' not in session:
        flash('No pending return transaction!', 'error')
        return redirect(url_for('transactions'))
    
    return_data = session['return_transaction']
    transactions = load_json(TRANSACTIONS_FILE)
    books = load_json(BOOKS_FILE)
    
    # Find transaction
    transaction = None
    for t in transactions:
        if t['id'] == return_data['transaction_id']:
            transaction = t
            break
    
    if request.method == 'POST':
        fine_paid = request.form.get('fine_paid') == 'on'
        remarks = request.form.get('remarks', '')
        
        if return_data['fine'] > 0 and not fine_paid:
            flash('Please pay the fine to complete the return!', 'error')
            return render_template('pay_fine.html', transaction=transaction, 
                                 return_data=return_data)
        
        # Complete return
        transaction['actual_return_date'] = return_data['actual_return_date']
        transaction['fine'] = return_data['fine']
        transaction['fine_paid'] = fine_paid
        transaction['return_remarks'] = remarks
        transaction['status'] = 'returned'
        
        # Make book available again
        books[transaction['serial']]['available'] = True
        
        save_json(TRANSACTIONS_FILE, transactions)
        save_json(BOOKS_FILE, books)
        
        # Clear session
        session.pop('return_transaction', None)
        
        flash('Book returned successfully!', 'success')
        return redirect(url_for('transactions'))
    
    return render_template('pay_fine.html', transaction=transaction, 
                         return_data=return_data)

# Reports Routes
@app.route('/reports')
def reports():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    books = load_json(BOOKS_FILE)
    members = load_json(MEMBERS_FILE)
    transactions = load_json(TRANSACTIONS_FILE)
    
    # Statistics
    stats = {
        'total_books': len(books),
        'available_books': sum(1 for b in books.values() if b['available']),
        'issued_books': sum(1 for b in books.values() if not b['available']),
        'total_members': len(members),
        'active_members': sum(1 for m in members.values() if m['status'] == 'active'),
        'total_transactions': len(transactions),
        'active_issues': sum(1 for t in transactions if t['status'] == 'issued')
    }
    
    return render_template('reports.html', stats=stats, books=books, 
                         members=members, transactions=transactions)

if __name__ == '__main__':
    app.run(debug=True, port=5000)