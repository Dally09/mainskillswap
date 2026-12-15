from django.shortcuts import render, redirect

# Create your views here.
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction

from .forms import SignUpForm, ProfileForm
from .models import Profile
from wallet.models import Wallet


def register_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':

        form = SignUpForm(request.POST)

        if form.is_valid():
            with transaction.atomic():
                user = form.save()

                # The signals create the profile and wallet.
                login(request, user)

            messages.success(
                request,
                "Your SkillSwap account has been created successfully!"
            )

            return redirect('accounts:dashboard')

    else:

        form = SignUpForm()

    return render(
        request,
        'accounts/register.html',
        {'form': form}
    )


@login_required
def dashboard(request):
    profile, _ = Profile.objects.get_or_create(
        user=request.user
    )

    wallet, _ = Wallet.objects.get_or_create(
        user=request.user
    )

    context = {
        'profile': profile,
        'wallet': wallet,
    }

    return render(
        request,
        'accounts/dashboard.html',
        context
    )


@login_required
def profile_update(request):
    profile, _ = Profile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':

        form = ProfileForm(
            request.POST,
            instance=profile
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Your profile has been updated."
            )

            return redirect('accounts:profile')

    else:

        form = ProfileForm(instance=profile)

    return render(
        request,
        'accounts/profile.html',
        {'form': form}
    )
