# app.py
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'geoffrey2025'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tips.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Tip(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    author = db.Column(db.String(50), nullable=False)
    text = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

with app.app_context():
    db.create_all()

@app.route('/')
def home():
    tips = Tip.query.order_by(Tip.created_at.desc()).limit(5).all()
    return render_template('home.html', tips=tips)

@app.route('/submit_tip', methods=['GET', 'POST'])
def submit_tip():
    if request.method == 'POST':
        author = request.form['author']
        text = request.form['text']
        tip = Tip(author=author, text=text)
        db.session.add(tip)
        db.session.commit()
        flash('Tip submitted!', 'success')
        return redirect(url_for('home'))
    return render_template('submit_tip.html')

@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        if request.form.get('password') == 'geoffrey2025':
            session['is_admin'] = True
            flash('Login successful!', 'success')
            return redirect(url_for('admin'))
        flash('Wrong password!', 'error')
    return render_template('admin_login.html')

@app.route('/admin')
def admin():
    if not session.get('is_admin'):
        return redirect(url_for('admin_login'))
    tips = Tip.query.order_by(Tip.created_at.desc()).all()
    return render_template('admin.html', tips=tips)

@app.route('/admin_logout')
def admin_logout():
    session.pop('is_admin', None)
    flash('Logged out.', 'info')
    return redirect(url_for('home'))

if __name__ == '__main__':
    with app.app_context():
        print("=== AVAILABLE ENDPOINTS ===")
        for rule in app.url_map.iter_rules():
            print(f"{rule.endpoint}: {rule.rule}")
    app.run(debug=True)
