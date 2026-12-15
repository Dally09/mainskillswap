from django.urls import path

from . import views


app_name = 'bookings'


urlpatterns = [

    # Instructor availability
    path(
        'availability/',
        views.availability_manage,
        name='availability'
    ),

    path(
        'availability/<int:pk>/delete/',
        views.availability_delete,
        name='availability_delete'
    ),


    # Booking creation
    path(
        'request/<int:skill_id>/',
        views.booking_create,
        name='create'
    ),


    # Booking management
    path(
        'my-bookings/',
        views.my_bookings,
        name='my_bookings'
    ),

    path(
        '<int:booking_id>/respond/',
        views.booking_respond,
        name='respond'
    ),

    path(
        '<int:booking_id>/cancel/',
        views.booking_cancel,
        name='cancel'
    ),

]