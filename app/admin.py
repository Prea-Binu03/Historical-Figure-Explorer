from django.contrib import admin
from .models import (
    Place, Booking, Payment,
    Feedback, QuizQuestion, QuizResult,
    ChatbotResponse
)

admin.site.register(Place)
admin.site.register(Booking)
admin.site.register(Payment)
admin.site.register(Feedback)
admin.site.register(QuizQuestion)
admin.site.register(QuizResult)
admin.site.register(ChatbotResponse)

