from flask import Flask, render_template, request, redirect
from flask_sqlalchemy import SQLAlchemy
import random
import string
import validators

app = Flask(__name__)

# Database Configuration
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# Database Model
class URL(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    original_url = db.Column(db.String(500), nullable=False)
    short_code = db.Column(db.String(10), unique=True, nullable=False)


# Generate Random Short Code
def generate_short_code(length=6):
    characters = string.ascii_letters + string.digits

    while True:
        code = ''.join(random.choice(characters) for _ in range(length))

        existing = URL.query.filter_by(short_code=code).first()

        if not existing:
            return code


# Home Page
@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":

        original_url = request.form["original_url"]

        # Validate URL
        if not validators.url(original_url):
            return "Invalid URL"

        short_code = generate_short_code()

        new_url = URL(
            original_url=original_url,
            short_code=short_code
        )

        db.session.add(new_url)
        db.session.commit()

        short_url = request.host_url + short_code

        return render_template(
            "index.html",
            short_url=short_url
        )

    return render_template("index.html")


# Redirect Short URL to Original URL
@app.route("/<short_code>")
def redirect_url(short_code):

    url = URL.query.filter_by(short_code=short_code).first()

    if url:
        return redirect(url.original_url)

    return "URL Not Found"


# View All Saved URLs (For Testing)
@app.route("/all")
def all_urls():

    urls = URL.query.all()

    output = ""

    for url in urls:
        output += f"{url.short_code} ---> {url.original_url}<br>"

    return output


# Run Application
if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=True)