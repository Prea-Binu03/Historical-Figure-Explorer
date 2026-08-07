from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required


import qrcode
from reportlab.pdfgen import canvas

from .models import (
    Place, Booking, Payment,
    QuizQuestion, QuizResult,
    Feedback, ChatbotResponse
)

# ------------------ HOME -----------------------
def home(request):
    return render(request, "home.html")


# ------------------ AUTH -----------------------
def signup_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken")
            return redirect("register")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered")
            return redirect("register")

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        # ✅ SUCCESS MESSAGE AFTER REGISTRATION
        messages.success(request, "Registration successful. Please login.")
        return redirect("login")

    return render(request, "register.html")

def login_view(request):
    if request.method == "POST":
        user = authenticate(
            username=request.POST.get("username"),
            password=request.POST.get("password")
        )

        if user:
            if user.is_staff:
                messages.error(request, "Admin must login from admin panel")
                return redirect("/admin/")
            login(request, user)
            return redirect("dashboard")

        messages.error(request, "Invalid login details")

    return render(request, "login.html")


def logout_view(request):
    logout(request)
    return redirect("home")

def forgot_password(request):
    if request.method == "POST":
        username = request.POST.get("username")
        new_password = request.POST.get("new_password")
        confirm_password = request.POST.get("confirm_password")

        if new_password != confirm_password:
            messages.error(request, "Passwords do not match")
            return redirect("forgot_password")

        try:
            user = User.objects.get(username=username)
            user.set_password(new_password)
            user.save()
            messages.success(request, "Password changed successfully. Please login.")
            return redirect("login")
        except User.DoesNotExist:
            messages.error(request, "User not found")

    return render(request, "forgot_password.html")


# ------------------ DASHBOARD -----------------------
@login_required
def dashboard(request):
    # ---------- HANDLE FEEDBACK SUBMISSION ----------
    if request.method == "POST":
        place_id = request.POST.get("place_id")
        rating = request.POST.get("rating")
        comment = request.POST.get("comment")
        photo = request.FILES.get("photo")

        place = get_object_or_404(Place, id=place_id)

        Feedback.objects.create(
            user=request.user,
            place=place,
            rating=rating,
            comment=comment,
            photo=photo
        )

        messages.success(request, "Feedback submitted successfully")
        return redirect("dashboard")

    # ---------- LOAD DASHBOARD ----------
    return render(request, "dashboard.html", {
        "bookings": Booking.objects.filter(user=request.user),
        "feedbacks": Feedback.objects.filter(user=request.user),
        "quiz_count": QuizQuestion.objects.count(),
        "places": Place.objects.all()   # ✅ THIS FIXES DROPDOWN
    })


# ------------------ PLACES -----------------------
def place_list(request):
    q = request.GET.get("q", "")
    places = Place.objects.filter(title__icontains=q)
    return render(request, "places.html", {
        "places": places,
        "q": q
    })


def place_detail(request, id):
    place = get_object_or_404(Place, id=id)
    reviews = Feedback.objects.filter(place=place).select_related("user")

    if request.method == "POST" and request.user.is_authenticated:
        Feedback.objects.create(
            user=request.user,
            place=place,
            rating=request.POST.get("rating"),
            comment=request.POST.get("comment"),
            photo=request.FILES.get("photo")
        )
        messages.success(request, "Review added successfully")
        return redirect("place_detail", id=id)

    return render(request, "place_detail.html", {
        "place": place,
        "reviews": reviews
    })



# ------------------ BOOKING + PAYMENT -----------------------
@login_required
def book_place(request, id):
    place = get_object_or_404(Place, id=id)

    if request.method == "POST":
        date = request.POST.get("date")
        members = int(request.POST.get("members", 1))  # 👈 GET MEMBERS
        total_amount = place.price * members           # 👈 CALCULATE PRICE

        booking = Booking.objects.create(
            user=request.user,
            place=place,
            date=date,
            members=members,
            status="Pending"
        )

        Payment.objects.create(
            booking=booking,
            amount=total_amount,   # 👈 SAVE TOTAL AMOUNT
            method="Google Pay",
            status="Unpaid"
        )

        return redirect("payment", booking_id=booking.id)

    return render(request, "booking.html", {"place": place})



@login_required
def payment_page(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    payment = get_object_or_404(Payment, booking=booking)
    return render(request, "payment.html", {
        "booking": booking,
        "payment": payment
    })


@login_required
def payment_confirm(request, booking_id):
    payment = Payment.objects.get(booking_id=booking_id)
    payment.status = "Paid"
    payment.save()

    booking = payment.booking
    booking.status = "Confirmed"
    booking.save()

    return render(request, "payment_success.html", {
        "booking": booking
    })


@login_required
def my_bookings(request):
    return render(request, "booking_list.html", {
        "bookings": Booking.objects.filter(user=request.user)
    })


@login_required
def booking_detail(request, id):
    booking = get_object_or_404(Booking, id=id, user=request.user)
    payment = get_object_or_404(Payment, booking=booking)

    return render(request, "booking_detail.html", {
        "booking": booking,
        "payment": payment
    })


# ------------------ PDF TICKET + QR -----------------------
@login_required
def generate_ticket(request, id):
    booking = get_object_or_404(Booking, id=id, user=request.user)
    payment = get_object_or_404(Payment, booking=booking)

    if payment.status != "Paid":
        messages.error(request, "Payment not completed")
        return redirect("dashboard")

    qr_url = request.build_absolute_uri(
        f"/verify/{booking.qr_token}/"
    )
    qr_img = qrcode.make(qr_url)

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename=ticket_{id}.pdf'

    pdf = canvas.Canvas(response)
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(140, 800, "Historical Place Entry Ticket")

    pdf.setFont("Helvetica", 12)
    pdf.drawString(100, 760, f"Booking ID: {booking.id}")
    pdf.drawString(100, 740, f"Visitor: {booking.user.username}")
    pdf.drawString(100, 720, f"Place: {booking.place.title}")
    pdf.drawString(100, 700, f"City: {booking.place.city}")
    pdf.drawString(100, 680, f"Visit Date: {booking.date}")
    pdf.drawString(100, 660, f"Amount Paid: ₹{payment.amount}")

    pdf.drawInlineImage(qr_img, 350, 620, 150, 150)
    pdf.drawString(100, 620, "Scan QR Code at Entry Gate")

    pdf.showPage()
    pdf.save()

    return response


# ------------------ QR VERIFY -----------------------
def verify_ticket(request, token):
    try:
        booking = Booking.objects.get(qr_token=token)
        payment = Payment.objects.get(booking=booking)

        if payment.status == "Paid":
            return render(request, "ticket_valid.html", {
                "booking": booking
            })
    except Booking.DoesNotExist:
        pass

    return render(request, "ticket_invalid.html")



@login_required
def quiz(request):
    # get all questions
    all_questions = list(QuizQuestion.objects.all())

    # initialize quiz session
    if "quiz_data" not in request.session:
        request.session["quiz_data"] = {
            "questions": [q.id for q in all_questions],
            "answers": {},
            "score": 0
        }

    quiz_data = request.session["quiz_data"]
    question_ids = quiz_data["questions"]
    questions = list(QuizQuestion.objects.filter(id__in=question_ids))

    index = int(request.GET.get("q", 0))

    # ================= QUIZ FINISHED =================
    if index >= len(questions):
        results = []

        for q in questions:
            user_ans = quiz_data["answers"].get(str(q.id))

            # get user answer text (A/B/C/D → option_a/option_b/...)
            user_text = None
            if user_ans:
                user_text = getattr(q, f"option_{user_ans.lower()}")

            # get correct answer text
            correct_text = getattr(q, f"option_{q.correct.lower()}")

            results.append({
                "question": q,                   # full object (image, text)
                "user_ans": user_ans,             # A / B / C / D
                "user_text": user_text,           # Akbar
                "correct_ans": q.correct,         # A / B / C / D
                "correct_text": correct_text,     # Shah Jahan
                "is_correct": user_ans == q.correct
            })

        # save quiz result
        QuizResult.objects.create(
            user=request.user,
            score=quiz_data["score"]
        )

        # clear session
        request.session.pop("quiz_data")

        return render(request, "quiz_result.html", {
            "score": quiz_data["score"],
            "total": len(questions),
            "results": results
        })

    # ================= SHOW QUESTION =================
    question = questions[index]

    # ================= HANDLE ANSWER =================
    if request.method == "POST":
        selected = request.POST.get("ans")

        quiz_data["answers"][str(question.id)] = selected

        if selected == question.correct:
            quiz_data["score"] += 1

        request.session.modified = True
        return redirect(f"/quiz/?q={index + 1}")

    return render(request, "quiz.html", {
        "question": question,
        "index": index + 1,
        "total": len(questions)
    })
# ------------------ CHATBOT -----------------------
@login_required
def chat_page(request):
    return render(request, "chat.html")


@login_required
def chat_api(request):
    msg = request.POST.get("message", "").lower()

    for c in ChatbotResponse.objects.all():
        if c.keyword.lower() in msg:
            return render(request, "chat_response.html", {
                "reply": c.response
            })

    return render(request, "chat_response.html", {
        "reply": "I don’t understand, try asking differently."
    })


# ------------------ FEEDBACK LIST -----------------------
@login_required
def feedback_list(request):
    feedbacks = Feedback.objects.select_related("user", "place").order_by("-created_at")
    return render(request, "feedback_list.html", {"feedbacks": feedbacks})

# ------------------ INDIA HISTORY -----------------------
def india_history(request):
    return render(request, "india_history.html")
