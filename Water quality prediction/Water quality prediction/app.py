from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'super_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
db = SQLAlchemy(app)

# --- User Model ---
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

# --- Routes ---
@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        email = request.form['email']
        password = generate_password_hash(request.form['password'])

        if User.query.filter_by(email=email).first():
            return "User already exists. Try login."

        user = User(email=email, password=password)
        db.session.add(user)
        db.session.commit()
        return redirect(url_for('login'))

    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            session['user'] = user.email
            return redirect(url_for('dashboard'))
        return "Invalid credentials"

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

# --- Dashboard page ---
@app.route("/dashboard")
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template("dashboard.html")

# --- About page ---
@app.route('/about')
def about():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('about.html')

# --- Water Quality Prediction page ---
@app.route('/home', methods=['GET', 'POST'])
def home():
    if 'user' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        try:
            # Collect inputs from form
            ph = float(request.form['pH'])
            ec = float(request.form['E.C'])
            tds = float(request.form['TDS'])
            ca = float(request.form['Ca'])
            mg = float(request.form['Mg'])
            na = float(request.form['Na'])
            k = float(request.form['K'])
            cl = float(request.form['Cl'])
            so4 = float(request.form['SO4'])
            f = float(request.form['F'])
            no3 = float(request.form['NO3'])
            th = float(request.form['T.H'])
            sar = float(request.form['SAR'])
            rsc = float(request.form['RSC'])
            season = request.form['season']

            # --- Simple Water Quality Calculation Logic ---
            score = 0

            # pH check
            if 6.5 <= ph <= 8.5:
                score += 10
            else:
                score -= 5

            # TDS check
            if tds <= 500:
                score += 10
            elif tds <= 1000:
                score += 5
            else:
                score -= 5

            # Hardness
            if th <= 300:
                score += 10
            else:
                score -= 5

            # Nitrate check
            if no3 <= 45:
                score += 10
            else:
                score -= 10

            # Fluoride check
            if f <= 1.5:
                score += 10
            else:
                score -= 5

            # EC check
            if ec <= 1500:
                score += 10
            else:
                score -= 5

            # Sodium check
            if na <= 200:
                score += 10
            else:
                score -= 5

            # Season effect
            if season == "Summer":
                score -= 2
            elif season == "Monsoon":
                score += 2
            elif season == "Winter":
                score += 1

            # Final prediction
            if score >= 50:
                result = "✅ Water Quality: Good (Safe for Drinking)"
            elif 30 <= score < 50:
                result = "⚠️ Water Quality: Moderate (Needs Treatment)"
            else:
                result = "❌ Water Quality: Poor (Not Safe for Drinking)"

            return render_template('result.html', prediction=result)

        except Exception as e:
            return f"Error: {str(e)}"

    return render_template('home.html')


@app.route('/Watersources')
def Watersources():
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template('Watersources.html')


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host="0.0.0.0", port=5001)
