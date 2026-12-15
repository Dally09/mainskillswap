from django.shortcuts import render


def custom_404(request, exception):
    return render(
        request,
        '404.html',
        status=404
    )

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db.models import Q

from skills.models import Skill
from bookings.models import Booking
from wallet.models import Wallet


@login_required
def home(request):

    # Get the user's wallet.
    wallet = Wallet.objects.filter(
        user=request.user
    ).first()

    # Count the user's active skill listings.
    my_skills_count = Skill.objects.filter(
        owner=request.user,
        is_active=True
    ).count()

    # Get upcoming bookings involving the user.
    upcoming_bookings = Booking.objects.filter(

        Q(learner=request.user) |
        Q(instructor=request.user),

        status__in=[
            'PENDING',
            'AWAITING_PAYMENT',
            'CONFIRMED'
        ],

        scheduled_for__gte=timezone.now()

    ).select_related(
        'skill',
        'learner',
        'instructor'
    ).order_by(
        'scheduled_for'
    )[:5]

    # Show recently published skills from other users.
    featured_skills = Skill.objects.filter(
        is_active=True
    ).exclude(
        owner=request.user
    ).select_related(
        'owner',
        'category'
    ).order_by(
        '-created_at'
    )[:6]

    context = {

        'wallet': wallet,

        'my_skills_count': my_skills_count,

        'upcoming_bookings': upcoming_bookings,

        'featured_skills': featured_skills,

    }

    return render(
        request,
        'home.html',
        context
    )