from django.test import TestCase, override_settings
from django.urls import reverse
from datetime import date

from .models import Hotel, Room, RoomType, Booking, Payment, Review


# MODEL TESTS

class HotelModelTest(TestCase):

    def test_create_hotel(self):
        hotel = Hotel.objects.create(
            name="Test Hotel",
            location="Chennai",
            description="A beautiful test hotel"
        )
        self.assertEqual(hotel.name, "Test Hotel")
        self.assertEqual(hotel.location, "Chennai")
        self.assertEqual(Hotel.objects.count(), 1)

    def test_hotel_string_representation(self):
        hotel = Hotel.objects.create(
            name="Grand Palace Hotel",
            location="Chennai",
            description="Luxury hotel"
        )
        self.assertEqual(str(hotel), "Grand Palace Hotel")


class RoomModelTest(TestCase):

    def test_create_room(self):
        hotel = Hotel.objects.create(
            name="Grand Palace Hotel",
            location="Chennai",
            description="Luxury hotel"
        )
        room_type = RoomType.objects.create(
            name="Deluxe",
            description="Deluxe room"
        )
        room = Room.objects.create(
            hotel=hotel,
            room_type=room_type,
            room_number="101",
            price=2500,
            is_available=True
        )

        self.assertEqual(room.room_number, "101")
        self.assertEqual(room.hotel.name, "Grand Palace Hotel")
        self.assertEqual(room.room_type.name, "Deluxe")
        self.assertTrue(room.is_available)
        self.assertEqual(str(room), "101")


class BookingModelTest(TestCase):

    def test_create_booking(self):
        hotel = Hotel.objects.create(
            name="Grand Palace Hotel",
            location="Chennai",
            description="Luxury hotel"
        )
        room = Room.objects.create(
            hotel=hotel,
            room_number="101",
            price=2500
        )
        booking = Booking.objects.create(
            customer_name="Test Customer",
            room=room,
            check_in=date(2027, 1, 5),
            check_out=date(2027, 1, 8),
            total_price=7500
        )

        self.assertEqual(booking.customer_name, "Test Customer")
        self.assertEqual(booking.room.room_number, "101")
        self.assertEqual(str(booking), "Test Customer")


class PaymentModelTest(TestCase):

    def test_create_payment(self):
        hotel = Hotel.objects.create(
            name="Grand Palace Hotel",
            location="Chennai",
            description="Luxury hotel"
        )
        room = Room.objects.create(
            hotel=hotel,
            room_number="102",
            price=2500
        )
        booking = Booking.objects.create(
            customer_name="Test Customer",
            room=room,
            check_in=date(2027, 1, 5),
            check_out=date(2027, 1, 8),
            total_price=7500
        )
        payment = Payment.objects.create(
            booking=booking,
            payment_method="UPI",
            amount=7500,
            payment_status="Success"
        )

        self.assertEqual(payment.payment_method, "UPI")
        self.assertEqual(payment.payment_status, "Success")
        self.assertEqual(payment.amount, 7500)


class ReviewModelTest(TestCase):

    def test_create_review(self):
        hotel = Hotel.objects.create(
            name="Grand Palace Hotel",
            location="Chennai",
            description="Luxury hotel"
        )
        room = Room.objects.create(
            hotel=hotel,
            room_number="103",
            price=2500
        )
        booking = Booking.objects.create(
            customer_name="Preethi",
            room=room,
            check_in=date(2027, 1, 5),
            check_out=date(2027, 1, 8),
            total_price=7500
        )
        review = Review.objects.create(
            booking=booking,
            guest_name="Preethi",
            rating=5,
            comment="Excellent hotel!"
        )

        self.assertEqual(review.guest_name, "Preethi")
        self.assertEqual(review.rating, 5)
        self.assertEqual(str(review), "Preethi - 5/5")


# VIEW TESTS

@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class BookingViewsTest(TestCase):

    def setUp(self):
        self.hotel = Hotel.objects.create(
            name="Grand Palace Hotel",
            location="Chennai",
            description="Luxury hotel"
        )
        self.room = Room.objects.create(
            hotel=self.hotel,
            room_number="101",
            price=2500,
            is_available=True
        )

        self.booking = Booking.objects.create(
            customer_name="Test Customer",
            room=self.room,
            check_in=date(2027, 1, 5),
            check_out=date(2027, 1, 8),
            total_price=7500
        )

    def test_home_page(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home.html')

    def test_rooms_page(self):
        response = self.client.get(reverse('rooms'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'rooms.html')

    def test_hotel_detail_page(self):
        response = self.client.get(
            reverse('hotel_detail', args=[self.hotel.id])
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'hotel_detail.html')

    def test_booking_page(self):
        response = self.client.get(reverse('book_room'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'booking.html')

    def test_successful_booking(self):
        response = self.client.post(
            reverse('book_room'),
            {
                'customer_name': 'New Customer',
                'customer_email': 'test@example.com',
                'room_id': self.room.id,
                'check_in': '2027-02-01',
                'check_out': '2027-02-04'
            }
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'confirmation.html')
        self.assertEqual(Booking.objects.count(), 2)

    def test_invalid_booking_dates(self):
        response = self.client.post(
            reverse('book_room'),
            {
                'customer_name': 'New Customer',
                'customer_email': 'test@example.com',
                'room_id': self.room.id,
                'check_in': '2027-02-05',
                'check_out': '2027-02-04'
            }
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'booking.html')
        self.assertEqual(Booking.objects.count(), 1)

    def test_overlapping_booking(self):
        response = self.client.post(
            reverse('book_room'),
            {
                'customer_name': 'Another Customer',
                'customer_email': 'test@example.com',
                'room_id': self.room.id,
                'check_in': '2027-01-06',
                'check_out': '2027-01-09'
            }
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'booking.html')
        self.assertEqual(Booking.objects.count(), 1)

    def test_payment_page(self):
        response = self.client.get(
            reverse('payment', args=[self.booking.id])
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'payment.html')

    def test_successful_payment(self):
        response = self.client.post(
            reverse('payment', args=[self.booking.id]),
            {
                'payment_method': 'UPI',
                'payment_result': 'Success'
            }
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'payment_success.html')
        self.assertEqual(Payment.objects.count(), 1)

    def test_guest_checkin(self):
        response = self.client.get(
            reverse('guest_checkin', args=[self.booking.id])
        )
        self.assertEqual(response.status_code, 200)
        self.booking.refresh_from_db()
        self.assertTrue(self.booking.is_checked_in)

    def test_guest_checkout(self):
        self.booking.is_checked_in = True
        self.booking.save()

        response = self.client.get(
            reverse('guest_checkout', args=[self.booking.id])
        )
        self.assertEqual(response.status_code, 200)
        self.booking.refresh_from_db()
        self.assertTrue(self.booking.is_checked_out)

    def test_review_page(self):
        response = self.client.get(reverse('submit_review'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'review.html')

    def test_submit_review(self):
        response = self.client.post(
            reverse('submit_review'),
            {
                'booking_id': self.booking.id,
                'guest_name': 'Test Customer',
                'rating': '5',
                'comment': 'Excellent hotel!'
            }
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'review_success.html')
        self.assertEqual(Review.objects.count(), 1)

    def test_booking_history_page(self):
        response = self.client.get(
            reverse('booking_history'),
            {'customer_name': 'Test Customer'}
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'booking_history.html')

    def test_analytics_page(self):
        response = self.client.get(reverse('analytics'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'analytics.html')