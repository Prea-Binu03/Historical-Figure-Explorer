from django.db import models
from django.contrib.auth.models import User
import uuid


# ---------------------------
# HISTORICAL PLACES
# ---------------------------
class Place(models.Model):
    title = models.CharField(max_length=200)
    city = models.CharField(max_length=150)
    description = models.TextField()
    price = models.IntegerField()
    image = models.ImageField(upload_to='places/')

    def __str__(self):
        return self.title



# ---------------------------
# BOOKING
# ---------------------------
import uuid

class Booking(models.Model):
    STATUS_CHOICES = (
        ("Pending", "Pending"),
        ("Confirmed", "Confirmed"),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    place = models.ForeignKey(Place, on_delete=models.CASCADE)
    members = models.PositiveIntegerField(default=1) 
    date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Pending")

    qr_token = models.UUIDField(default=uuid.uuid4, editable=False)

    def __str__(self):
        return f"{self.user.username} → {self.place.title}"




# ---------------------------
# PAYMENT
# ---------------------------
class Payment(models.Model):
    METHOD_CHOICES = (
        ("Google Pay", "Google Pay"),
        ("Paytm", "Paytm"),
    )

    STATUS_CHOICES = (
        ("Unpaid", "Unpaid"),
        ("Paid", "Paid"),
    )

    booking = models.OneToOneField(Booking, on_delete=models.CASCADE)
    amount = models.IntegerField()
    method = models.CharField(max_length=50, choices=METHOD_CHOICES, default="Google Pay")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Unpaid")

    def __str__(self):
        return f"{self.booking.user.username} → {self.status}"



# ---------------------------
# QUIZ QUESTION
# ---------------------------
class QuizQuestion(models.Model):
    question = models.CharField(max_length=500)
    image = models.ImageField(upload_to="quiz/", null=True, blank=True)

    option_a = models.CharField(max_length=200)
    option_b = models.CharField(max_length=200)
    option_c = models.CharField(max_length=200, blank=True)
    option_d = models.CharField(max_length=200, blank=True)

    correct = models.CharField(max_length=1)

    def __str__(self):
        return self.question[:50]


# ---------------------------
# QUIZ RESULT
# ---------------------------
class QuizResult(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    score = models.IntegerField()
    taken_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} → {self.score}"



# ---------------------------
# FEEDBACK
# ---------------------------
class Feedback(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    place = models.ForeignKey(Place, on_delete=models.CASCADE)

    rating = models.IntegerField()  # 1–5 stars
    comment = models.TextField()
    photo = models.ImageField(upload_to="reviews/", null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} → {self.place.title}"


# ---------------------------
# AI CHATBOT (Admin Controlled)
# ---------------------------
class ChatbotResponse(models.Model):
    keyword = models.CharField(max_length=200)
    response = models.TextField()

    def __str__(self):
        return self.keyword
