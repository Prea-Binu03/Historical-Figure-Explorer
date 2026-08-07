from django.urls import path
from . import views
from django.urls import path
from django.contrib.auth import views as auth_views
from .views import (
    forgot_password,
)

urlpatterns = [

    # HOME
    path('', views.home, name='home'),

    # AUTH
    path('accounts/login/', views.login_view),
    path('register/', views.signup_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
     # ✅ FORGOT PASSWORD
     path("forgot-password/", forgot_password, name="forgot_password"),

    # DASHBOARD
    path('dashboard/', views.dashboard, name='dashboard'),

    # PLACES
    path('places/', views.place_list, name='place_list'),
    path('places/<int:id>/', views.place_detail, name='place_detail'),

    # BOOKING + PAYMENT
    path('book/<int:id>/', views.book_place, name='book'),
    path('booking/<int:id>/', views.booking_detail, name='booking_detail'),
    path('bookings/', views.my_bookings, name='my_bookings'),

    path('payment/<int:booking_id>/', views.payment_page, name='payment'),
    path('payment/confirm/<int:booking_id>/', views.payment_confirm, name='payment_confirm'),

    # 🎫 TICKET + QR
    path('ticket/<int:id>/', views.generate_ticket, name='generate_ticket'),
    path('verify/<uuid:token>/', views.verify_ticket, name='verify_ticket'),

    # QUIZ (UPDATED ✅)
    path('quiz/', views.quiz, name='quiz'),

    # CHATBOT
    path('chat/', views.chat_page, name='chat'),
    path('chat/api/', views.chat_api, name='chat_api'),

    # FEEDBACK (LIST ONLY – SUBMIT IS IN place_detail)
    path('feedback/', views.feedback_list, name='feedback_list'),

    # INDIA HISTORY PAGE
    path('india-history/', views.india_history, name='india_history'),
]
