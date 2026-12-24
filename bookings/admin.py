from django.contrib import admin
from .models import Hotel, Room, Booking, RoomType, Guest, Staff, Payment, Review


@admin.register(Hotel)
class HotelAdmin(admin.ModelAdmin):
    list_display = ('name', 'location')
    search_fields = ('name', 'location')


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('room_number', 'hotel', 'room_type', 'price', 'is_available')
    list_filter = ('hotel', 'room_type', 'is_available')
    search_fields = ('room_number', 'hotel__name')


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        'customer_name',
        'room',
        'check_in',
        'check_out',
        'is_checked_in',
        'is_checked_out'
    )

    list_filter = ('is_checked_in', 'is_checked_out')

    search_fields = ('customer_name',)


@admin.register(RoomType)
class RoomTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name',)


@admin.register(Guest)
class GuestAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone')
    search_fields = ('name', 'email')


@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'role', 'phone')
    list_filter = ('role',)
    search_fields = ('name', 'email')
    


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('booking', 'payment_method', 'amount', 'payment_status')
    list_filter = ('payment_status', 'payment_method')
    search_fields = ('booking__customer_name',)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('guest_name', 'booking', 'rating', 'created_at')
    list_filter = ('rating',)
    search_fields = ('guest_name',)