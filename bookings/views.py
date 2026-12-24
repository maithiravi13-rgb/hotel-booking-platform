from django.shortcuts import render, redirect, get_object_or_404
from .models import Hotel, Room, Booking, Payment, Review
from datetime import datetime
from django.core.mail import send_mail
from django.db.models import Avg


# Home page
def home(request):
    hotels = Hotel.objects.all()
    return render(request, 'home.html', {'hotels': hotels})


# Display available rooms
def room_list(request):
    query = request.GET.get('q')
    rooms = Room.objects.filter(is_available=True)

    if query:
        rooms = rooms.filter(room_number__icontains=query)

    return render(request, 'rooms.html', {'rooms': rooms})


# Hotel details
def hotel_detail(request, hotel_id):
    hotel = get_object_or_404(Hotel, id=hotel_id)
    rooms = Room.objects.filter(hotel=hotel, is_available=True)

    return render(request, 'hotel_detail.html', {
        'hotel': hotel,
        'rooms': rooms
    })


# Book a room
def book_room(request):
    rooms = Room.objects.filter(is_available=True)

    if request.method == 'POST':
        customer_name = request.POST.get('customer_name')
        customer_email = request.POST.get('customer_email')
        room_id = request.POST.get('room_id')
        check_in = request.POST.get('check_in')
        check_out = request.POST.get('check_out')

        room = get_object_or_404(Room, id=room_id)

        check_in_date = datetime.strptime(check_in, '%Y-%m-%d').date()
        check_out_date = datetime.strptime(check_out, '%Y-%m-%d').date()

        if check_in_date >= check_out_date:
            return render(request, 'booking.html', {
                'rooms': rooms,
                'error': 'Check-out date must be after check-in date.'
            })

        overlapping = Booking.objects.filter(
            room=room,
            check_in__lt=check_out_date,
            check_out__gt=check_in_date
        ).exists()

        if overlapping:
            return render(request, 'booking.html', {
                'rooms': rooms,
                'error': 'This room is already booked for those dates. Please choose another.'
            })

        nights = (check_out_date - check_in_date).days
        total_price = room.price * nights

        booking = Booking.objects.create(
            customer_name=customer_name,
            room=room,
            check_in=check_in_date,
            check_out=check_out_date,
            total_price=total_price
        )
        send_mail(
    'Booking Confirmation - Grand Palace Hotel',
    f'Hello {customer_name}, your booking is confirmed! '
    f'Room: {room.room_number}.'
    f'Check-in: {check_in_date}. '
    f'Check-out: {check_out_date}. '
    f'Total Price: Rs. {total_price}.',
    None,
    [customer_email],
    fail_silently=False,
)

        return render(request, 'confirmation.html', {
            'booking': booking
        })

    return render(request, 'booking.html', {'rooms': rooms})


    # Payment system
def payment(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)

    if request.method == 'POST':
        payment_method = request.POST.get('payment_method')
        payment_result = request.POST.get('payment_result', 'Success')

        if payment_method not in ['Cash', 'UPI', 'Card']:
            return render(request, 'payment.html', {
                'booking': booking,
                'error': 'Please select a valid payment method.'
            })

        payment = Payment.objects.create(
            booking=booking,
            payment_method=payment_method,
            amount=booking.total_price,
            payment_status=payment_result
        )

        if payment_result == 'Failed':
            return render(request, 'payment_failed.html', {
                'payment': payment
            })

        return render(request, 'payment_success.html', {
            'payment': payment
        })

    return render(request, 'payment.html', {
        'booking': booking
    })

    # Guest Check-in
def guest_checkin(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)

    if not booking.is_checked_in:
        booking.is_checked_in = True
        booking.save()

    return render(request, 'checkin_success.html', {
        'booking': booking
    })


# Guest Check-out
def guest_checkout(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)

    if booking.is_checked_in and not booking.is_checked_out:
        booking.is_checked_out = True
        booking.save()

    return render(request, 'checkout_success.html', {
        'booking': booking
    })


# Guest Review
def submit_review(request):
    if request.method == 'POST':
        booking_id = request.POST.get('booking_id')
        guest_name = request.POST.get('guest_name')
        rating = request.POST.get('rating')
        comment = request.POST.get('comment')

        booking = get_object_or_404(Booking, id=booking_id)

        Review.objects.create(
            booking=booking,
            guest_name=guest_name,
            rating=rating,
            comment=comment
        )

        return render(request, 'review_success.html', {
            'guest_name': guest_name
        })

    return render(request, 'review.html')


    # Guest Booking History
def booking_history(request):
    bookings = []
    searched = False

    customer_name = request.GET.get('customer_name')

    if customer_name:
        bookings = Booking.objects.filter(
            customer_name__iexact=customer_name
        )
        searched = True

    return render(request, 'booking_history.html', {
        'bookings': bookings,
        'searched': searched
    })


    # Hotel Analytics Dashboard
def analytics(request):
    total_bookings = Booking.objects.count()
    total_rooms = Room.objects.count()
    total_reviews = Review.objects.count()

    average_rating = Review.objects.aggregate(
        average=Avg('rating')
    )['average']

    if average_rating is None:
        average_rating = 0

    return render(request, 'analytics.html', {
        'total_bookings': total_bookings,
        'total_rooms': total_rooms,
        'total_reviews': total_reviews,
        'average_rating': round(average_rating, 1)
    })