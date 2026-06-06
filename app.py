from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_mysqldb import MySQL
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'expenseiq_secret_key'

app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root123'
app.config['MYSQL_DB'] = 'expense_db'

mysql = MySQL(app)

# Sign In
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE username=%s AND password=%s",
                    (username, password))
        user = cur.fetchone()
        cur.close()

        if user:
            session['user_id'] = user[0]
            session['username'] = user[1]
            session['role'] = user[3]
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password!', 'danger')

    return render_template('login.html')

# Sign Up
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        confirm = request.form['confirm']
        role = request.form['role']

        if password != confirm:
            flash('Passwords do not match!', 'danger')
            return render_template('signup.html')

        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE username=%s", (username,))
        existing = cur.fetchone()

        if existing:
            flash('Username already exists! Please choose another.', 'danger')
            return render_template('signup.html')

        cur.execute("INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
                    (username, password, role))
        mysql.connection.commit()
        cur.close()

        flash('Account created successfully! Please sign in.', 'success')
        return redirect(url_for('login'))

    return render_template('signup.html')

# Dashboard
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    cur = mysql.connection.cursor()

    if session['role'] == 'admin':
        cur.execute("SELECT category, SUM(amount) FROM expenses GROUP BY category")
    else:
        cur.execute("SELECT category, SUM(amount) FROM expenses WHERE user_id=%s GROUP BY category",
                    (session['user_id'],))

    category_data = cur.fetchall()

    if session['role'] == 'admin':
        cur.execute("SELECT SUM(amount) FROM expenses")
    else:
        cur.execute("SELECT SUM(amount) FROM expenses WHERE user_id=%s",
                    (session['user_id'],))

    total = cur.fetchone()[0] or 0

    alerts = []
    cur.execute("SELECT category, budget_limit FROM budgets WHERE user_id=%s",
                (session['user_id'],))
    budgets = cur.fetchall()

    for budget in budgets:
        cur.execute("SELECT SUM(amount) FROM expenses WHERE user_id=%s AND category=%s",
                    (session['user_id'], budget[0]))
        spent = cur.fetchone()[0] or 0
        if spent > budget[1]:
            alerts.append(f"⚠️ You exceeded your budget for {budget[0]}!")

    cur.close()

    return render_template('dashboard.html',
                           category_data=category_data,
                           total=total,
                           alerts=alerts)

# View Expenses
@app.route('/expenses')
def expenses():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    cur = mysql.connection.cursor()

    if session['role'] == 'admin':
        cur.execute("SELECT * FROM expenses")
    else:
        cur.execute("SELECT * FROM expenses WHERE user_id=%s", (session['user_id'],))

    all_expenses = cur.fetchall()
    cur.close()

    return render_template('expenses.html', expenses=all_expenses)

# Add Expense
@app.route('/add', methods=['GET', 'POST'])
def add_expense():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        category = request.form['category']
        amount = request.form['amount']
        date = request.form['date']
        description = request.form['description']

        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO expenses (user_id, category, amount, date, description) VALUES (%s, %s, %s, %s, %s)",
                    (session['user_id'], category, amount, date, description))
        mysql.connection.commit()
        cur.close()

        flash('Expense added successfully!', 'success')
        return redirect(url_for('expenses'))

    return render_template('add.html')

# Edit Expense
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_expense(id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    cur = mysql.connection.cursor()

    if request.method == 'POST':
        category = request.form['category']
        amount = request.form['amount']
        date = request.form['date']
        description = request.form['description']

        cur.execute("UPDATE expenses SET category=%s, amount=%s, date=%s, description=%s WHERE id=%s",
                    (category, amount, date, description, id))
        mysql.connection.commit()
        cur.close()

        flash('Expense updated successfully!', 'success')
        return redirect(url_for('expenses'))

    cur.execute("SELECT * FROM expenses WHERE id=%s", (id,))
    expense = cur.fetchone()
    cur.close()

    return render_template('edit.html', expense=expense)

# Delete Expense
@app.route('/delete/<int:id>')
def delete_expense(id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM expenses WHERE id=%s", (id,))
    mysql.connection.commit()
    cur.close()

    flash('Expense deleted successfully!', 'success')
    return redirect(url_for('expenses'))

# Logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)