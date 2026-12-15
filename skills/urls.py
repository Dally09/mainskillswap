from django.urls import path

from . import views


app_name = 'skills'


urlpatterns = [

    path(
        '',
        views.skill_list,
        name='browse'
    ),

    path(
        'create/',
        views.skill_create,
        name='create'
    ),

    path(
        'my-listings/',
        views.my_listings,
        name='my_listings'
    ),

    path(
        '<int:pk>/',
        views.skill_detail,
        name='detail'
    ),

    path(
        '<int:pk>/edit/',
        views.skill_update,
        name='edit'
    ),

    path(
        '<int:pk>/delete/',
        views.skill_delete,
        name='delete'
    ),

]