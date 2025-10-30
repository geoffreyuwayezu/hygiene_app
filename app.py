from flask import Flask, render_template, request, flash, redirect, url_for, session, g
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired
from flask_babel import Babel, _
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///hygiene.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['LANGUAGES'] = ['en', 'fr', 'rw', 'sw']

db = SQLAlchemy(app)
babel = Babel(app)

@app.context_processor
def inject_now():
    return {'now': datetime.utcnow}

@babel.localeselector
def get_locale():
    return session.get('lang', request.accept_languages.best_match(app.config['LANGUAGES']))

@app.before_request
def before_request():
    g.current_lang = session.get('lang', 'en')

# MODELS
class Tip(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    author = db.Column(db.String(100), nullable=False)
    text = db.Column(db.Text, nullable=False)
    location = db.Column(db.String(100))
    sector = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    date_time = db.Column(db.DateTime, nullable=False)
    location = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Video(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title_en = db.Column(db.String(200), nullable=False)
    title_fr = db.Column(db.String(200), default='')
    title_rw = db.Column(db.String(200), default='')
    title_sw = db.Column(db.String(200), default='')
    url = db.Column(db.String(500), nullable=False)
    upload_date = db.Column(db.DateTime, default=datetime.utcnow)

# FORM
class TipForm(FlaskForm):
    author = StringField(_('Your Name'), validators=[DataRequired()])
    text = TextAreaField(_('Your Hygiene Tip'), validators=[DataRequired()])
    location = StringField(_('Location (Optional)'))
    sector = StringField(_('Sector (Optional)'))
    submit = SubmitField(_('Submit Tip'))

# ROUTES
@app.route('/')
def home():
    tips = Tip.query.order_by(Tip.created_at.desc()).limit(5).all()
    return render_template('home.html', tips=tips)

@app.route('/submit_tip', methods=['GET', 'POST'])
def submit_tip():
    form = TipForm()
    if form.validate_on_submit():
        tip = Tip(
            author=form.author.data,
            text=form.text.data,
            location=form.location.data or None,
            sector=form.sector.data or None
        )
        db.session.add(tip)
        db.session.commit()
        flash(_('Thank you! Your tip has been submitted.'), 'success')
        return redirect(url_for('home'))
    return render_template('submit_tip.html', form=form)

@app.route('/videos')
def videos():
    video_list = Video.query.order_by(Video.upload_date.desc()).all()
    for video in video_list:
        lang = g.current_lang
        video.title = getattr(video, f'title_{lang}', video.title_en)
    return render_template('videos.html', videos=video_list)

@app.route('/events')
def events():
    event_list = Event.query.order_by(Event.date_time.desc()).all()
    return render_template('events.html', events=event_list)

@app.route('/learn')
def learn():
    return render_template('learn.html')

@app.route('/map')
def map_page():
    return render_template('map.html')

@app.route('/set_language', methods=['POST'])
def set_language():
    lang = request.form.get('lang')
    if lang in app.config['LANGUAGES']:
        session['lang'] = lang
    return redirect(request.referrer or url_for('home'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
