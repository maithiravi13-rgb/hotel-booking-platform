from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('rooms/', views.room_list, name='rooms'),
    path('book/', views.book_room, name='book_room'),
    path('hotel/<int:hotel_id>/', views.hotel_detail, name='hotel_detail'),
    path('payment/<int:booking_id>/',views.payment,name='payment'),
    path('checkin/<int:booking_id>/', views.guest_checkin, name='guest_checkin'),
    path('checkout/<int:booking_id>/', views.guest_checkout, name='guest_checkout'),
    path('review/', views.submit_review, name='submit_review'),
    path('booking-history/', views.booking_history, name='booking_history'),
    path('analytics/', views.analytics, name='analytics'),
]