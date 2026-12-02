from flask import Flask, render_template, request, jsonify, redirect, session
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS

app = Flask(__name__)

# =========================================================
# APP CONFIGURATION
# =========================================================

app.secret_key = "cinebook_secret_key"

# Session browser close ஆன பிறகு expire ஆகும்
app.config["SESSION_PERMANENT"] = False

CORS(app)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///movie.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# =========================================================
# USER MODEL
# =========================================================

class User(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(100),
        nullable=False
    )

    email = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    phone = db.Column(
        db.String(20),
        nullable=False
    )

    password = db.Column(
        db.String(100),
        nullable=False
    )


# =========================================================
# MOVIE MODEL
# =========================================================

class Movie(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    title = db.Column(
        db.String(100),
        nullable=False
    )

    description = db.Column(
        db.String(200)
    )

    poster = db.Column(
        db.String(500)
    )


# =========================================================
# BOOKING MODEL
# =========================================================

class Booking(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_name = db.Column(
        db.String(100)
    )

    movie_id = db.Column(
        db.Integer
    )

    movie_title = db.Column(
        db.String(100)
    )

    seat_number = db.Column(
        db.String(200)
    )

    booking_date = db.Column(
        db.String(20)
    )

    show_time = db.Column(
        db.String(50)
    )


# =========================================================
# REGISTER / SIGN UP
# =========================================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name")
        email = request.form.get("email")
        phone = request.form.get("phone")
        password = request.form.get("password")

        # Check empty fields
        if not name or not email or not phone or not password:

            return "Please fill all fields."

        # Check existing email
        existing_user = User.query.filter_by(
            email=email
        ).first()

        if existing_user:

            return "Email already registered. Please Login."

        # Create user
        new_user = User(
            name=name,
            email=email,
            phone=phone,
            password=password
        )

        db.session.add(new_user)
        db.session.commit()

        return redirect("/login")

    return render_template("register.html")


# =========================================================
# LOGIN
# =========================================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email")
        password = request.form.get("password")

        user = User.query.filter_by(
            email=email,
            password=password
        ).first()

        if user:

            # Save login information
            session["user_id"] = user.id
            session["user_name"] = user.name
            session["user_email"] = user.email

            return redirect("/")

        return "Invalid Email or Password."

    return render_template("login.html")


# =========================================================
# LOGOUT
# =========================================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")


# =========================================================
# HOME PAGE
# =========================================================

@app.route("/")
def home():

    # Login check
    if "user_id" not in session:

        return redirect("/login")

    movies = Movie.query.all()

    return render_template(
        "home.html",
        movies=movies
    )


# =========================================================
# BOOKING PAGE
# =========================================================

@app.route("/book/<int:movie_id>")
def book(movie_id):

    if "user_id" not in session:

        return redirect("/login")

    movie = db.session.get(
        Movie,
        movie_id
    )

    if not movie:

        return "Movie Not Found", 404

    return render_template(
        "book.html",
        movie=movie
    )


# =========================================================
# SEATS PAGE
# =========================================================

@app.route("/seats/<int:movie_id>")
def seats(movie_id):

    if "user_id" not in session:

        return redirect("/login")

    movie = db.session.get(
        Movie,
        movie_id
    )

    if not movie:

        return "Movie Not Found", 404

    return render_template(
        "seats.html",
        movie=movie
    )


# =========================================================
# GET MOVIES API
# =========================================================

@app.route("/movies")
def get_movies():

    if "user_id" not in session:

        return jsonify({
            "message": "Please login first"
        }), 401

    movies = Movie.query.all()

    return jsonify([

        {
            "id": movie.id,
            "title": movie.title,
            "description": movie.description,
            "poster": movie.poster
        }

        for movie in movies

    ])


# =========================================================
# GET BOOKED SEATS
# =========================================================

@app.route("/booked-seats/<int:movie_id>")
def booked_seats(movie_id):

    if "user_id" not in session:

        return jsonify({
            "message": "Please login first"
        }), 401

    booking_date = request.args.get(
        "booking_date"
    )

    show_time = request.args.get(
        "show_time"
    )

    bookings = Booking.query.filter_by(

        movie_id=movie_id,

        booking_date=booking_date,

        show_time=show_time

    ).all()

    booked_seats = []

    for booking in bookings:

        if booking.seat_number:

            booked_seats.append(
                booking.seat_number
            )

    return jsonify({

        "bookedSeats": booked_seats

    })


# =========================================================
# BOOK SEATS
# =========================================================

@app.route("/book-seats", methods=["POST"])
def book_seats():

    if "user_id" not in session:

        return jsonify({
            "message": "Please login first"
        }), 401

    data = request.get_json()

    if not data:

        return jsonify({
            "message": "Invalid booking data"
        }), 400

    movie_id = data.get("movie_id")
    seats = data.get("seats")
    booking_date = data.get("booking_date")
    show_time = data.get("show_time")

    # =====================================================
    # VALIDATION
    # =====================================================

    if not movie_id:

        return jsonify({
            "message": "Movie ID is missing"
        }), 400

    if not seats or not isinstance(seats, list):

        return jsonify({
            "message": "Please select at least one seat"
        }), 400

    if not booking_date:

        return jsonify({
            "message": "Booking date is missing"
        }), 400

    if not show_time:

        return jsonify({
            "message": "Show time is missing"
        }), 400

    # =====================================================
    # FIND MOVIE
    # =====================================================

    movie = db.session.get(
        Movie,
        movie_id
    )

    if not movie:

        return jsonify({
            "message": "Movie not found"
        }), 404

    # =====================================================
    # REMOVE DUPLICATE SEATS
    # =====================================================

    seats = list(dict.fromkeys(seats))

    # =====================================================
    # CHECK ALREADY BOOKED SEATS
    # =====================================================

    for seat in seats:

        existing_booking = Booking.query.filter_by(

            movie_id=movie_id,

            booking_date=booking_date,

            show_time=show_time,

            seat_number=seat

        ).first()

        if existing_booking:

            return jsonify({

                "message": f"{seat} is already booked"

            }), 400

    # =====================================================
    # PRICE CALCULATION
    # =====================================================

    regular_price = 150
    premium_price = 200

    regular_count = 0
    premium_count = 0

    for seat in seats:

        row = seat[0].upper()

        # A-D = Regular
        if row in ["A", "B", "C", "D"]:

            regular_count += 1

        # E-H = Premium
        elif row in ["E", "F", "G", "H"]:

            premium_count += 1

        else:

            return jsonify({

                "message": f"Invalid seat: {seat}"

            }), 400

    regular_amount = (
        regular_count * regular_price
    )

    premium_amount = (
        premium_count * premium_price
    )

    total_amount = (
        regular_amount +
        premium_amount
    )

    # =====================================================
    # SAVE BOOKINGS
    # =====================================================

    booking_ids = []

    for seat in seats:

        new_booking = Booking(

            user_name=session.get(
                "user_name",
                "Guest"
            ),

            movie_id=movie_id,

            movie_title=movie.title,

            seat_number=seat,

            booking_date=booking_date,

            show_time=show_time

        )

        db.session.add(new_booking)

        # Get generated ID
        db.session.flush()

        booking_ids.append(
            new_booking.id
        )

    db.session.commit()

    # =====================================================
    # SAVE LAST BOOKING INFORMATION
    # =====================================================

    session["last_booking_ids"] = booking_ids

    session["last_booking_movie_id"] = movie_id

    session["last_booking_date"] = booking_date

    session["last_booking_show_time"] = show_time

    session["last_booking_total"] = total_amount

    session["last_booking_regular_count"] = regular_count

    session["last_booking_premium_count"] = premium_count

    # =====================================================
    # SUCCESS
    # =====================================================

    return jsonify({

        "message": "Booking Successful",

        "movie": movie.title,

        "seats": seats,

        "booking_date": booking_date,

        "show_time": show_time,

        "regular_count": regular_count,

        "premium_count": premium_count,

        "total_amount": total_amount,

        "redirect": "/confirmation"

    })


# =========================================================
# CONFIRMATION PAGE
# =========================================================

@app.route("/confirmation")
def confirmation():

    if "user_id" not in session:

        return redirect("/login")

    booking_ids = session.get(
        "last_booking_ids"
    )

    if not booking_ids:

        return redirect("/")

    # Get bookings
    bookings = Booking.query.filter(
        Booking.id.in_(booking_ids)
    ).order_by(
        Booking.id.asc()
    ).all()

    if not bookings:

        return redirect("/")

    first_booking = bookings[0]

    # =====================================================
    # SEAT LIST
    # =====================================================

    seat_numbers = []

    for booking in bookings:

        if booking.seat_number:

            seat_numbers.append(
                booking.seat_number
            )

    # Natural sorting
    seat_numbers.sort(
        key=lambda x: (
            x[0],
            int(x[1:])
        )
    )

    # =====================================================
    # MOVIE
    # =====================================================

    movie = db.session.get(
        Movie,
        first_booking.movie_id
    )

    if not movie:

        return "Movie Not Found", 404

    # =====================================================
    # BOOKING INFORMATION
    # =====================================================

    regular_count = session.get(
        "last_booking_regular_count",
        0
    )

    premium_count = session.get(
        "last_booking_premium_count",
        0
    )

    total_amount = session.get(
        "last_booking_total",
        0
    )

    # =====================================================
    # SEND DATA TO HTML
    # =====================================================

    return render_template(

        "confirmation.html",

        movie=movie,

        booking={

            "id": first_booking.id,

            "booking_date":
                first_booking.booking_date,

            "show_time":
                first_booking.show_time,

            "seats":
                ",".join(seat_numbers)

        },

        regular_count=regular_count,

        premium_count=premium_count,

        total_amount=total_amount

    )


# =========================================================
# MY BOOKINGS
# =========================================================

@app.route("/my-bookings")
def my_bookings():

    if "user_id" not in session:

        return redirect("/login")

    bookings = Booking.query.filter_by(

        user_name=session["user_name"]

    ).order_by(

        Booking.id.desc()

    ).all()

    return render_template(

        "my_bookings.html",

        bookings=bookings

    )


# =========================================================
# DATABASE
# =========================================================

with app.app_context():

    db.create_all()

    # Add movies only when database is empty
    if Movie.query.count() == 0:

        movie1 = Movie(

            title="Leo",

            description="Action Movie",

            poster="leo.jpg"

        )

        movie2 = Movie(

            title="Jailer",

            description="Superstar Movie",

            poster="jailer.jpg"

        )

        movie3 = Movie(

            title="Vaaranam Aayiram",

            description="Romantic Musical Drama",

            poster="vaaranam_aayiram.jpg"

        )

        db.session.add(movie1)

        db.session.add(movie2)

        db.session.add(movie3)

        db.session.commit()


# =========================================================
# RUN APPLICATION
# =========================================================

if __name__ == "__main__":

    app.run(
        debug=True
    )