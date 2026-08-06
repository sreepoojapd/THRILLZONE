from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from .models import Registration,Feedback,TicketBooking
import datetime,os,random,string,uuid
from django.contrib import messages
from django.db import connection
from django.contrib.auth.decorators import login_required
from django.core.files.storage import FileSystemStorage
from django.conf import settings
from django.utils import timezone
from datetime import datetime, timedelta, date
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt


# views.py
def get_rides():
    """Helper function to fetch rides from DB"""
    with connection.cursor() as cursor:
        cursor.execute("SELECT id, ride_name, ride_info, ride_image FROM ride_details")
        rides_raw = cursor.fetchall()

    # convert tuples to dicts (so template can use keys)
    rides = [
        {"id": r[0], "ride_name": r[1], "ride_info": r[2], "ride_image": r[3]}
        for r in rides_raw
    ]
    return rides

def home(request):
    rides = get_rides()
    return render(request, "home.html", {"rides": rides})

def user_home(request):
    rides = get_rides()
    return render(request, "user_home.html", {"rides": rides})

def admin_home(request):
    return render(request, 'admin_home.html')

# def tickets(request):
#     return render(request, 'tickets.html')

def feedback_page(request):
    return render(request, 'feedback.html')    

# Signup
# def signup(request):
#     if request.method == "POST":
#         name = request.POST.get('name')
#         email = request.POST.get('email')
#         password = request.POST.get('password')
        
#         if Registration.objects.filter(email=email).exists():
#             return render(request, 'signin.html', {"error": "Email already registered!"})
#         cursor = connection.cursor()
#         cursor.execute("INSERT INTO registration (name, email, password) VALUES (%s, %s, %s)", [name, email, password])
#         return redirect('signin')
#     return render(request, 'signup.html')
# Sign Up
def signup(request):
    if request.method == "POST":
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')

        # Check if email already exists
        if Registration.objects.filter(email=email).exists():
            return render(request, 'home.html', {
                "error": "Email already registered!",
                "active_tab": "signup"
            })
        # Insert new user
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO registration (name, email, password) VALUES (%s, %s, %s)",
            [name, email, password]
        )
        messages.success(request, "Account created successfully! Please sign in.")
        return render(request, 'home.html', {"active_tab": "signin"})

    return render(request, 'home.html', {"active_tab": "signup"})


# Sign In
def signin(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')

        cursor = connection.cursor()
        cursor.execute(
            "SELECT * FROM registration WHERE email=%s AND password=%s",
            [email, password]
        )
        user = cursor.fetchone()

        if user:
            request.session['registration_id'] = user[0]
            request.session['registration_name'] = user[1]
            return redirect('user_home')
        else:
            return render(request, 'home.html', {
                "error": "Invalid Credentials!",
                "active_tab": "signin"
            })

    return render(request, 'home.html', {"active_tab": "signin"})


# Feedback
def feedback_page(request):
    registration_id = request.session.get('registration_id')
    if not registration_id:
        return redirect('signin')  # Redirect if not logged in

    # Handle feedback submission (POST)
    if request.method == "POST":
        rating = int(request.POST.get("rating", 0))
        comment = request.POST.get("comment", "")
        
        photo = None
        if 'photo' in request.FILES:
            file = request.FILES['photo']
            fs = FileSystemStorage(location='media/feedback_photos')
            filename = fs.save(file.name, file)
            photo = f'feedback_photos/{filename}'

        Feedback.objects.create(
            user_id=registration_id,
            rating=rating,
            comment=comment,
            photo=photo,
            created_at=datetime.now()
        )
        return redirect('feedback_page')

    # Base queryset
    feedbacks = Feedback.objects.all().order_by('-created_at')

    # Apply filters (from GET request)
    rating = request.GET.get('rating')
    filter_type = request.GET.get('filter_type')  # new param for exact/gte
    with_photo = request.GET.get('with_photo')

    if rating:
        if filter_type == "gte":
            feedbacks = feedbacks.filter(rating__gte=int(rating))
        else:
            feedbacks = feedbacks.filter(rating=int(rating))

    if with_photo:
        feedbacks = feedbacks.exclude(photo="").exclude(photo__isnull=True)

    # Include user names
    feedback_list = []
    for f in feedbacks:
        user_name = Registration.objects.get(id=f.user_id).name
        feedback_list.append({
            "rating": f.rating,
            "comment": f.comment,
            "photo": f.photo,
            "user_name": user_name,
            "created_at": f.created_at,
        })

    return render(request, "feedback.html", {"feedbacks": feedback_list})


def logout(request):
    request.session.flush()
    return redirect('signin')


def lost_found(request):
    registration_id = request.session.get("registration_id")
    if not registration_id:
        # Not logged in, show modal with Sign In tab on home page
        return render(request, 'home.html', {
            "active_tab": "signin",
            "error": "Please sign in to access Lost & Found."
        })

    # Logged in, handle POST for new lost item
    if request.method == "POST" and "title" in request.POST:
        title = request.POST.get("title")
        description = request.POST.get("description")
        photo = None

        if "photo" in request.FILES:
            photo_file = request.FILES["photo"]
            fs = FileSystemStorage(location='media/lost_photos')
            filename = fs.save(photo_file.name, photo_file)
            photo = f'lost_photos/{filename}'

        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO lost_items (title, description, photo, user_id)
                VALUES (%s, %s, %s, %s)
            """, [title, description, photo, registration_id])

        return redirect("lost_found")  # Refresh page after POST

    # Fetch lost items and comments
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT li.id, li.title, li.description, li.photo, r.name, li.created_at
            FROM lost_items li
            JOIN registration r ON li.user_id = r.id
            ORDER BY li.created_at DESC
        """)
        items = cursor.fetchall()

    data = []
    for item in items:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT c.id, c.comment, r.name, c.created_at
                FROM lost_comments c
                JOIN registration r ON c.user_id = r.id
                WHERE c.lost_item_id = %s
                ORDER BY c.created_at ASC
            """, [item[0]])
            comments = cursor.fetchall()
        data.append({"item": item, "comments": comments})

    return render(request, "lost_found.html", {"data": data})


def add_comment(request, item_id):
    registration_id = request.session.get("registration_id")
    if not registration_id:
        # Not logged in, redirect to home page with Sign In tab
        return render(request, 'home.html', {
            "active_tab": "signin",
            "error": "Please sign in to add a comment."
        })

    if request.method == "POST":
        comment = request.POST.get("text")
        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO lost_comments (lost_item_id, comment, user_id)
                VALUES (%s, %s, %s)
            """, [item_id, comment, registration_id])

    return redirect("lost_found")


def generate_ticket_id():
    return ''.join(random.choices('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=8))


# Generate random 8-character ticket ID
def generate_ticket_id():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

# Tickets page & booking creation
def tickets(request):
    registration_id = request.session.get("registration_id")
    if not registration_id:
        return redirect("signin")

    # Ticket and food prices
    adult_price = 1000.00
    child_price = 899.99
    food_prices = {"pizza": 299, "burger": 199, "icecream": 99, "drink": 59}

    if request.method == "POST":
        num_adults = int(request.POST.get("adults", 1))
        num_children = int(request.POST.get("children", 0))
        delivery_location = request.POST.get("delivery_location", "")
        visit_date = request.POST.get("visit_date")

        # Get food quantities safely
        pizza_qty = int(request.POST.get("pizza_qty", 0))
        burger_qty = int(request.POST.get("burger_qty", 0))
        icecream_qty = int(request.POST.get("icecream_qty", 0))
        drink_qty = int(request.POST.get("drink_qty", 0))

        # Build food summary string
        food_items = []
        if pizza_qty > 0:
            food_items.append(f"Pizza x{pizza_qty}")
        if burger_qty > 0:
            food_items.append(f"Burger x{burger_qty}")
        if icecream_qty > 0:
            food_items.append(f"Ice Cream x{icecream_qty}")
        if drink_qty > 0:
            food_items.append(f"Drink x{drink_qty}")

        food = ", ".join(food_items) if food_items else "No Food"

        # Calculate total amount
        total_amount = (num_adults * adult_price) + (num_children * child_price)
        total_amount += (pizza_qty * food_prices["pizza"] +
                         burger_qty * food_prices["burger"] +
                         icecream_qty * food_prices["icecream"] +
                         drink_qty * food_prices["drink"])

        ticket_id = generate_ticket_id()

        booking = TicketBooking.objects.create(
            user_id=registration_id,
            num_adults=num_adults,
            num_children=num_children,
            food=food,  # ✅ now stores actual items
            ticket_id=ticket_id,
            delivery_location=delivery_location,
            booking_date=visit_date,
            payment_status="Pending",
            total_amount=total_amount
        )

        return redirect("dummy_payment", booking_id=booking.book_id)

    # Get last booking for navbar
    last_booking = TicketBooking.objects.filter(user_id=registration_id).order_by("-created_at").first()
    return render(request, "tickets.html", {"last_booking": last_booking})


def dummy_payment(request, booking_id):
    booking = get_object_or_404(TicketBooking, book_id=booking_id)

    if request.method == "POST":
        action = request.POST.get("action")
        booking.payment_status = "Paid" if action == "pay" else "Failed"
        booking.save()
        return redirect("ticket_success", booking_id=booking.book_id)

    # Pass the total_amount to template
    return render(request, "dummy_payment.html", {"booking": booking, "total_amount": booking.total_amount})


def ticket_success(request, booking_id):
    booking = get_object_or_404(TicketBooking, book_id=booking_id)
    return render(request, "ticket_success.html", {"booking": booking})


def my_ticket(request):
    registration_id = request.session.get("registration_id")
    if not registration_id:
        return redirect("signin")
    
    # Fetch the latest **paid** booking
    booking = TicketBooking.objects.filter(
        user_id=registration_id,
        payment_status="Paid"
    ).order_by("-created_at").first()
    
    if not booking:
        # No ticket yet
        return render(request, "ticket_success.html", {"error": "No tickets found."})
    
    return render(request, "ticket_success.html", {"booking": booking})

def safety(request):
    return render(request, "safety.html")


def play_quiz(request):
    # Ensure user logged in
    user_id = request.session.get("registration_id")
    if not user_id:
        return render(request, 'home.html', {
            "active_tab": "signin",
            "error": "Please sign in to play quiz."
        })

    # Check if user already attempted quiz
    with connection.cursor() as cursor:
        cursor.execute("SELECT score FROM quiz_attempts WHERE user_id=%s", [user_id])
        attempt = cursor.fetchone()

    if attempt:
        return render(request, "play_quiz.html", {
            "already_attempted": True,
            "score": attempt[0],
            "ticket": attempt[0] >= 15
        })

    # Fetch questions
    with connection.cursor() as cursor:
        cursor.execute("SELECT id, question, option1, option2, option3, option4 FROM quiz_questions")
        questions = cursor.fetchall()

    if request.method == "POST":
        score = 0
        with connection.cursor() as cursor:
            for q in questions:
                qid = q[0]
                selected = request.POST.get(f"q{qid}")
                if selected:
                    cursor.execute("SELECT correct_option FROM quiz_questions WHERE id=%s", [qid])
                    correct_option = cursor.fetchone()[0]
                    if int(selected) == int(correct_option):   # 🔥 FIX
                        score += 1

            # Save attempt
            cursor.execute("""
                INSERT INTO quiz_attempts (user_id, score, submitted_at)
                VALUES (%s, %s, %s)
            """, [user_id, score, timezone.now()])

        return render(request, "play_quiz.html", {
            "submitted": True,
            "score": score,
            "ticket": score >= 15
        })

    return render(request, "play_quiz.html", {"questions": questions})


def free_ticket(request):
    # Ensure user logged in
    registration_id = request.session.get("registration_id")
    if not registration_id:
        return render(request, "home.html", {
            "active_tab": "signin",
            "error": "Please sign in to view your ticket."
        })

    # Fetch attempt
    with connection.cursor() as cursor:
        cursor.execute("SELECT score FROM quiz_attempts WHERE user_id=%s", [registration_id])
        attempt = cursor.fetchone()

    if not attempt:
        # User has not attempted yet
        return redirect("play_quiz")

    score = attempt[0]
    if score < 15:
        return render(request, "free_ticket.html", {"not_eligible": True})

    # Get user info (from registration table)
    with connection.cursor() as cursor:
        cursor.execute("SELECT name, email FROM registration WHERE id=%s", [registration_id])
        user = cursor.fetchone()

    # Add issue + expiry date
    current_date = datetime.now()
    expiry_date = current_date + timedelta(days=7)

    return render(request, "free_ticket.html", {
        "name": user[0],
        "email": user[1],
        "score": score,
        "current_date": current_date,
        "expiry_date": expiry_date
    })

#------------------------ADMIN VIEWS------------------------------------------------------------

# Hardcoded admin credentials
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

def admin_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            request.session["is_admin"] = True
            return redirect("admin_home")
        else:
            return render(request, "admin_login.html", {"error": "Invalid credentials!"})

    return render(request, "admin_login.html")


def admin_home(request):
    if not request.session.get("is_admin"):  # not logged in
        return redirect("admin_login")
    
    return render(request, "admin_home.html")


def admin_logout(request):
    request.session.flush()
    return redirect("admin_login")

def admin_feedbacks(request):
    # fetch all feedbacks ordered by newest first
    feedbacks = Feedback.objects.all().order_by('-created_at')

    feedback_list = []
    for f in feedbacks:
        # Ensure created_at is datetime
        created_at = f.created_at
        if isinstance(created_at, str):
            # convert string to datetime if needed
            from datetime import datetime
            created_at = datetime.fromisoformat(created_at)

        try:
            user = Registration.objects.get(id=f.user_id)
            user_name = user.name
        except Registration.DoesNotExist:
            user_name = "Unknown User"

        feedback_list.append({
            "id": f.id,
            "rating": f.rating,
            "comment": f.comment,
            "photo": f.photo,
            "user_name": user_name,
            "created_at": created_at,
        })

    # DEBUG: print feedback list length
    print("DEBUG: feedback_list =", len(feedback_list))

    return render(request, "admin_feedback.html", {"feedbacks": feedback_list})


def delete_feedback(request, feedback_id):
    try:
        fb = Feedback.objects.get(id=feedback_id)
        fb.delete()
    except Feedback.DoesNotExist:
        pass
    return redirect("admin_feedbacks")


def admin_lost_found(request):
    lost_items = []

    with connection.cursor() as cursor:
        # Fetch lost items with reporting user name
        cursor.execute("""
            SELECT li.id, li.title, li.description, li.photo, r.name, li.created_at
            FROM lost_items li
            JOIN registration r ON li.user_id = r.id
            ORDER BY li.created_at DESC
        """)
        items = cursor.fetchall()

    for item in items:
        lost_item_id = item[0]

        # Fetch comments for this lost item
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT c.comment, r.name, c.created_at
                FROM lost_comments c
                JOIN registration r ON c.user_id = r.id
                WHERE c.lost_item_id = %s
                ORDER BY c.created_at ASC
            """, [lost_item_id])
            comments_raw = cursor.fetchall()

        comments = []
        for c in comments_raw:
            comments.append({
                "text": c[0],
                "commented_by": c[1],
                "created_at": c[2],
            })

        lost_items.append({
            "title": item[1],
            "description": item[2],
            "photo": item[3],
            "user_name": item[4],
            "created_at": item[5],
            "comments": comments,
        })

    return render(request, "admin_lost_found.html", {"lost_items": lost_items})


def admin_tickets(request):
    today_str = date.today().isoformat()  # "YYYY-MM-DD"

    query = request.GET.get("ticket_id", "")

    # Today's tickets
    todays_tickets = TicketBooking.objects.filter(
        payment_status="Paid",
        booking_date=today_str
    ).order_by("-created_at")

    # Upcoming tickets (future dates)
    upcoming_tickets = TicketBooking.objects.filter(
        payment_status="Paid",
        booking_date__gt=today_str
    ).order_by("booking_date")

    if query:
        todays_tickets = todays_tickets.filter(ticket_id=query)
        upcoming_tickets = upcoming_tickets.filter(ticket_id=query)

    context = {
        "todays_tickets": todays_tickets,
        "upcoming_tickets": upcoming_tickets,
        "query": query,
    }
    return render(request, "admin_ticket.html", context)


@csrf_exempt
def verify_ticket(request):
    if request.method == "POST":
        ticket_id = request.POST.get("ticket_id")
        today_str = date.today().isoformat()

        try:
            t = TicketBooking.objects.get(
                ticket_id=ticket_id,
                payment_status="Paid",
                booking_date=today_str  # ✅ restrict only today
            )
            if not t.is_verified:
                t.is_verified = True
                t.save(update_fields=["is_verified"])
            return JsonResponse({"status": "success", "ticket_id": ticket_id})
        except TicketBooking.DoesNotExist:
            return JsonResponse({"status": "not_found"})  # ❌ Not today's ticket
    return JsonResponse({"status": "error"})


def admin_rides(request):
    if request.method == "POST":
        ride_name = request.POST.get("ride_name")
        ride_info = request.POST.get("ride_info")
        ride_image = request.FILES.get("ride_image")

        # Save uploaded image
        if ride_image:
            with open("media/" + ride_image.name, "wb+") as destination:
                for chunk in ride_image.chunks():
                    destination.write(chunk)
            image_path = "media/" + ride_image.name
        else:
            image_path = None

        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO ride_details (ride_name, ride_info, ride_image) VALUES (%s, %s, %s)",
                [ride_name, ride_info, image_path]
            )

        messages.success(request, "✅ Ride details submitted successfully!")
        return redirect("admin_rides")

    # Fetch all rides
    with connection.cursor() as cursor:
        cursor.execute("SELECT id, ride_name, ride_info, ride_image FROM ride_details")
        rides_raw = cursor.fetchall()

    # Convert tuples to dictionaries
    rides = [
        {"id": r[0], "ride_name": r[1], "ride_info": r[2], "ride_image": r[3]}
        for r in rides_raw
    ]

    return render(request, "admin_rides.html", {"rides": rides})


def delete_ride(request, ride_id):
    with connection.cursor() as cursor:
        cursor.execute("DELETE FROM ride_details WHERE id = %s", [ride_id])
    messages.success(request, "🗑️ Ride deleted successfully!")
    return redirect("admin_rides")

def manage_questions(request):
    # ADD NEW QUESTION
    if request.method == "POST" and "add_question" in request.POST:
        q = request.POST.get("question")
        o1 = request.POST.get("option1")
        o2 = request.POST.get("option2")
        o3 = request.POST.get("option3")
        o4 = request.POST.get("option4")
        correct = request.POST.get("correct_option")
        with connection.cursor() as cursor:
            cursor.execute("""
                INSERT INTO quiz_questions (question, option1, option2, option3, option4, correct_option)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, [q, o1, o2, o3, o4, correct])
        return redirect("manage_questions")

    # DELETE QUESTION
    if request.method == "POST" and "delete_question" in request.POST:
        qid = request.POST.get("qid")
        with connection.cursor() as cursor:
            cursor.execute("DELETE FROM quiz_questions WHERE id = %s", [qid])
        return redirect("manage_questions")

    # EDIT QUESTION
    if request.method == "POST" and "edit_question" in request.POST:
        qid = request.POST.get("qid")
        q = request.POST.get("question")
        o1 = request.POST.get("option1")
        o2 = request.POST.get("option2")
        o3 = request.POST.get("option3")
        o4 = request.POST.get("option4")
        correct = request.POST.get("correct_option")
        with connection.cursor() as cursor:
            cursor.execute("""
                UPDATE quiz_questions
                SET question=%s, option1=%s, option2=%s, option3=%s, option4=%s, correct_option=%s
                WHERE id=%s
            """, [q, o1, o2, o3, o4, correct, qid])
        return redirect("manage_questions")

    # FETCH ALL
    with connection.cursor() as cursor:
        cursor.execute("SELECT id, question, option1, option2, option3, option4, correct_option FROM quiz_questions")
        questions = cursor.fetchall()

    return render(request, "manage_questions.html", {"questions": questions})

