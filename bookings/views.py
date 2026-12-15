from django.shortcuts import render

# Create your views here.
from datetime import datetime, timedelta

from wallet.services import (
    spend_credits_for_booking,
    refund_credits_for_booking,
    award_instructor_credits,
    InsufficientCredits
)

from django.shortcuts import (
    render,
    redirect,
    get_object_or_404
)

from django.contrib import messages

from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model

from django.db import transaction

from django.db.models import Q

from django.http import Http404

from django.utils import timezone

from django.views.decorators.http import require_POST

from skills.models import Skill

from .models import Booking, InstructorAvailability

from .forms import (
    BookingRequestForm,
    InstructorAvailabilityForm
)

User = get_user_model()


@login_required
def availability_manage(request):
    if request.method == 'POST':

        form = InstructorAvailabilityForm(request.POST)

        if form.is_valid():

            availability = form.save(commit=False)

            availability.instructor = request.user

            with transaction.atomic():

                # Lock this instructor's user row so that
                # concurrent availability changes are serialized.
                User.objects.select_for_update().get(
                    pk=request.user.pk
                )

                overlapping = InstructorAvailability.objects.filter(

                    instructor=request.user,

                    weekday=availability.weekday,

                    is_active=True,

                    start_time__lt=availability.end_time,

                    end_time__gt=availability.start_time

                ).exists()

                if overlapping:

                    form.add_error(
                        None,
                        'This time overlaps with an existing availability window.'
                    )

                else:

                    availability.save()

                    messages.success(
                        request,
                        'Your availability has been saved.'
                    )

                    return redirect(
                        'bookings:availability'
                    )

    else:

        form = InstructorAvailabilityForm()

    availability_windows = InstructorAvailability.objects.filter(
        instructor=request.user
    )

    context = {

        'form': form,

        'availability_windows': availability_windows,

    }

    return render(
        request,
        'bookings/availability.html',
        context
    )


@login_required
@require_POST
def availability_delete(request, pk):
    with transaction.atomic():
        User.objects.select_for_update().get(
            pk=request.user.pk
        )

        availability = get_object_or_404(
            InstructorAvailability.objects.select_for_update(),
            pk=pk,
            instructor=request.user
        )

        availability.delete()

    messages.success(
        request,
        'Availability window removed.'
    )

    return redirect(
        'bookings:availability'
    )


def instructor_is_available(instructor, starts_at, ends_at):
    local_start = timezone.localtime(starts_at)

    local_end = timezone.localtime(ends_at)

    # We do not support sessions crossing midnight.
    if local_start.date() != local_end.date():
        return False

    return InstructorAvailability.objects.filter(

        instructor=instructor,

        weekday=local_start.weekday(),

        is_active=True,

        start_time__lte=local_start.time(),

        end_time__gte=local_end.time()

    ).exists()


def has_booking_conflict(
        instructor,
        starts_at,
        ends_at
):
    active_statuses = [
        'PENDING',
        'CONFIRMED'
    ]

    # All SkillSwap sessions have a maximum duration of 60 minutes.
    # Therefore, bookings starting earlier than this window
    # cannot overlap with the requested session.
    earliest_possible_start = starts_at - timedelta(
        minutes=60
    )

    existing_bookings = Booking.objects.filter(

        instructor=instructor,

        status__in=active_statuses,

        scheduled_for__gte=earliest_possible_start,

        scheduled_for__lt=ends_at

    )

    for booking in existing_bookings:

        existing_end = booking.ends_at

        # Support older bookings created before ends_at existed.
        if existing_end is None:
            existing_end = booking.scheduled_for + timedelta(
                minutes=booking.duration_minutes
            )

        if (
                booking.scheduled_for < ends_at
                and existing_end > starts_at
        ):
            return True

    return False


@login_required
def booking_create(request, skill_id):
    skill = get_object_or_404(

        Skill.objects.select_related(
            'owner',
            'category'
        ),

        pk=skill_id,

        is_active=True

    )

    # Users cannot book their own skills.
    if skill.owner_id == request.user.pk:
        messages.error(
            request,
            'You cannot book your own skill listing.'
        )

        return redirect(
            'skills:detail',
            pk=skill.pk
        )

    if request.method == 'POST':

        form = BookingRequestForm(
            request.POST,
            skill=skill
        )

    else:

        form = BookingRequestForm(
            skill=skill
        )

    if request.method == 'POST' and form.is_valid():

        data = form.cleaned_data

        booking_date = data['booking_date']

        booking_time = data['booking_time']

        payment_method = data['payment_method']

        # Combine the selected date and time.
        naive_start = datetime.combine(
            booking_date,
            booking_time
        )

        starts_at = timezone.make_aware(
            naive_start,
            timezone.get_current_timezone()
        )

        # Use the duration from the selected skill.
        duration = skill.duration_minutes

        ends_at = starts_at + timedelta(
            minutes=duration
        )

        if starts_at <= timezone.now():

            form.add_error(
                'booking_time',
                'Please select a future date and time.'
            )


        elif not instructor_is_available(
                skill.owner,
                starts_at,
                ends_at
        ):

            form.add_error(
                None,
                'The instructor is not available during this time.'
            )


        else:

            with transaction.atomic():

                # Lock the instructor record to prevent simultaneous
                # booking requests from passing the conflict check.
                instructor = User.objects.select_for_update().get(
                    pk=skill.owner_id
                )

                # Recheck the skill in case it was deactivated.
                current_skill = Skill.objects.get(
                    pk=skill.pk
                )

                if not current_skill.is_active:

                    form.add_error(
                        None,
                        'This skill is no longer available.'
                    )

                elif not instructor_is_available(
                        instructor,
                        starts_at,
                        ends_at
                ):

                    form.add_error(
                        None,
                        'The instructor is no longer available during this time.'
                    )

                elif has_booking_conflict(
                        instructor,
                        starts_at,
                        ends_at
                ):

                    form.add_error(
                        None,
                        'This time has already been requested or booked. Please select another time.'
                    )

                else:

                    cash_price = (
                        skill.cash_price_kes
                        if payment_method == 'CASH'
                        else 0
                    )

                    credit_cost = (
                        skill.credit_price
                        if payment_method == 'CREDITS'
                        else 0
                    )

                    instructor_credit_reward = skill.credit_price

                    booking = Booking.objects.create(

                        learner=request.user,

                        instructor=instructor,

                        skill=skill,

                        scheduled_for=starts_at,

                        ends_at=ends_at,

                        duration_minutes=duration,

                        payment_method=payment_method,

                        price_kes=cash_price,

                        credit_cost=credit_cost,

                        instructor_credit_reward=instructor_credit_reward,

                        learner_message=data['learner_message'],

                        status='PENDING'

                    )

                    if payment_method == 'CREDITS':
                        spend_credits_for_booking(booking)

                    messages.success(
                        request,
                        'Your booking request has been submitted successfully!'
                    )

                    return redirect(
                        'bookings:my_bookings'
                    )

    context = {

        'form': form,

        'skill': skill,

    }

    return render(
        request,
        'bookings/booking_create.html',
        context
    )


@login_required
def my_bookings(request):
    learner_bookings = Booking.objects.filter(

        learner=request.user

    ).select_related(

        'skill',
        'instructor'

    ).order_by(

        '-scheduled_for'

    )

    instructor_bookings = Booking.objects.filter(

        instructor=request.user

    ).select_related(

        'skill',
        'learner'

    ).order_by(

        '-scheduled_for'

    )

    context = {

        'learner_bookings': learner_bookings,

        'instructor_bookings': instructor_bookings,

    }

    return render(
        request,
        'bookings/my_bookings.html',
        context
    )


@login_required
@require_POST
def booking_respond(request, booking_id):
    action = request.POST.get('action')

    if action not in ['confirm', 'reject']:
        messages.error(
            request,
            'Invalid booking action.'
        )

        return redirect(
            'bookings:my_bookings'
        )

    with transaction.atomic():

        booking = get_object_or_404(

            Booking.objects.select_for_update(),

            pk=booking_id,

            instructor=request.user

        )

        if booking.status != 'PENDING':

            messages.error(
                request,
                'This booking is no longer awaiting a response.'
            )

        elif booking.scheduled_for <= timezone.now():

            booking.status = 'CANCELLED'

            booking.save(
                update_fields=['status', 'updated_at']
            )

            messages.error(
                request,
                'This booking has expired because its scheduled time has passed.'
            )

        elif action == 'confirm':

            booking.status = 'CONFIRMED'

            booking.save(
                update_fields=['status', 'updated_at']
            )

            messages.success(
                request,
                'Booking confirmed successfully.'
            )

        else:

            booking.status = 'REJECTED'

            booking.save(
                update_fields=['status', 'updated_at']
            )

            messages.success(
                request,
                'Booking request rejected.'
            )

    return redirect(
        'bookings:my_bookings'
    )


@login_required
@require_POST
def booking_cancel(request, booking_id):
    with transaction.atomic():

        booking = get_object_or_404(

            Booking.objects.select_for_update().filter(

                Q(learner=request.user) |

                Q(instructor=request.user)

            ),

            pk=booking_id

        )

        if booking.status not in [
            'PENDING',
            'CONFIRMED'
        ]:

            messages.error(
                request,
                'This booking cannot be cancelled.'
            )

        elif booking.scheduled_for <= timezone.now():

            messages.error(
                request,
                'This booking cannot be cancelled after its scheduled start time.'
            )

        else:

            booking.status = 'CANCELLED'

            booking.save(
                update_fields=['status', 'updated_at']
            )

            messages.success(
                request,
                'Booking cancelled successfully.'
            )

    return redirect(
        'bookings:my_bookings'
    )
