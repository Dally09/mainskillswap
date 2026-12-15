from django.db import transaction

from .models import Wallet, CreditTransaction


class InsufficientCredits(Exception):
    pass


@transaction.atomic
def spend_credits_for_booking(booking):

    wallet = Wallet.objects.select_for_update().get(
        user=booking.learner
    )

    existing_transaction = CreditTransaction.objects.filter(

        wallet=wallet,

        booking=booking,

        transaction_type='SPEND'

    ).first()

    # Prevent duplicate deductions.
    if existing_transaction:

        return existing_transaction


    amount = booking.credit_cost

    if amount <= 0:

        raise ValueError(
            'Credit cost must be greater than zero.'
        )


    if wallet.balance < amount:

        raise InsufficientCredits(
            'Your wallet does not have enough credits.'
        )


    wallet.balance -= amount

    wallet.save(
        update_fields=['balance', 'updated_at']
    )


    return CreditTransaction.objects.create(

        wallet=wallet,

        booking=booking,

        transaction_type='SPEND',

        amount=amount,

        description=(
            f"Credits reserved for booking #{booking.pk}"
        )

    )


@transaction.atomic
def refund_credits_for_booking(booking):

    wallet = Wallet.objects.select_for_update().get(
        user=booking.learner
    )

    spend_transaction = CreditTransaction.objects.filter(

        wallet=wallet,

        booking=booking,

        transaction_type='SPEND'

    ).first()


    if not spend_transaction:

        return None


    existing_refund = CreditTransaction.objects.filter(

        wallet=wallet,

        booking=booking,

        transaction_type='REFUND'

    ).first()


    if existing_refund:

        return existing_refund


    amount = spend_transaction.amount

    wallet.balance += amount

    wallet.save(
        update_fields=['balance', 'updated_at']
    )


    return CreditTransaction.objects.create(

        wallet=wallet,

        booking=booking,

        transaction_type='REFUND',

        amount=amount,

        description=(
            f"Credit refund for booking #{booking.pk}"
        )

    )


@transaction.atomic
def award_instructor_credits(booking):

    wallet = Wallet.objects.select_for_update().get(
        user=booking.instructor
    )

    existing_transaction = CreditTransaction.objects.filter(

        wallet=wallet,

        booking=booking,

        transaction_type='EARN'

    ).first()


    # Prevent awarding credits more than once.
    if existing_transaction:

        return existing_transaction


    amount = booking.instructor_credit_reward

    if amount <= 0:

        return None


    wallet.balance += amount

    wallet.save(
        update_fields=['balance', 'updated_at']
    )


    return CreditTransaction.objects.create(

        wallet=wallet,

        booking=booking,

        transaction_type='EARN',

        amount=amount,

        description=(
            f"Teaching reward for booking #{booking.pk}"
        )

    )