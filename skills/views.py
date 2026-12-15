from django.shortcuts import render, redirect, get_object_or_404

# Create your views here.

from django.contrib import messages

from django.contrib.auth.decorators import login_required

from django.views.decorators.http import require_POST

from django.core.paginator import Paginator

from django.db.models import Q

from django.http import Http404

from .models import Skill
from .forms import SkillForm, SkillSearchForm


def skill_list(request):
    skills = Skill.objects.filter(
        is_active=True
    ).select_related(
        'owner',
        'category'
    )

    search_form = SkillSearchForm(request.GET or None)

    if search_form.is_valid():

        data = search_form.cleaned_data

        keyword = data.get('q')
        category = data.get('category')
        payment_method = data.get('payment_method')
        min_price = data.get('min_price')
        max_price = data.get('max_price')
        sort = data.get('sort')

        # Search by skill title, description or instructor.
        if keyword:
            skills = skills.filter(

                Q(title__icontains=keyword) |

                Q(description__icontains=keyword) |

                Q(owner__username__icontains=keyword) |

                Q(owner__first_name__icontains=keyword) |

                Q(owner__last_name__icontains=keyword) |

                Q(category__name__icontains=keyword)

            )

        # Filter by category.
        if category:
            skills = skills.filter(
                category=category
            )

        # Filter by payment method.
        if payment_method == 'cash':

            skills = skills.filter(
                cash_price_kes__gt=0
            )

            price_field = 'cash_price_kes'

        elif payment_method == 'credits':

            skills = skills.filter(
                credit_price__gt=0
            )

            price_field = 'credit_price'

        else:

            price_field = None

        # Filter by minimum and maximum price.
        if price_field:

            if min_price is not None:
                skills = skills.filter(
                    **{f'{price_field}__gte': min_price}
                )

            if max_price is not None:
                skills = skills.filter(
                    **{f'{price_field}__lte': max_price}
                )

        # Sort results.
        if sort == 'price_low' and price_field:

            skills = skills.order_by(price_field)

        elif sort == 'price_high' and price_field:

            skills = skills.order_by(f'-{price_field}')

        else:

            skills = skills.order_by('-created_at')

    # Paginate results.
    paginator = Paginator(skills, 9)

    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    # Preserve search filters when changing pages.
    query_params = request.GET.copy()

    query_params.pop('page', None)

    context = {

        'page_obj': page_obj,

        'skills': page_obj.object_list,

        'search_form': search_form,

        'query_string': query_params.urlencode(),

    }

    return render(
        request,
        'skills/skill_list.html',
        context
    )


def skill_detail(request, pk):
    skill = get_object_or_404(
        Skill.objects.select_related(
            'owner',
            'category'
        ),
        pk=pk
    )

    # Inactive listings are visible only to their owners.
    if not skill.is_active and skill.owner_id != request.user.pk:
        raise Http404

    context = {
        'skill': skill
    }

    return render(
        request,
        'skills/skill_detail.html',
        context
    )


@login_required
def skill_create(request):
    if request.method == 'POST':

        form = SkillForm(request.POST)

        if form.is_valid():
            skill = form.save(commit=False)

            # Automatically assign the logged-in user.
            skill.owner = request.user

            skill.save()

            messages.success(
                request,
                'Your skill has been published successfully!'
            )

            return redirect(
                'skills:detail',
                pk=skill.pk
            )

    else:

        form = SkillForm()

    context = {
        'form': form,
        'page_title': 'Offer a Skill',
        'button_text': 'Publish Skill'
    }

    return render(
        request,
        'skills/skill_form.html',
        context
    )


@login_required
def skill_update(request, pk):
    skill = get_object_or_404(
        Skill,
        pk=pk,
        owner=request.user
    )

    if request.method == 'POST':

        form = SkillForm(
            request.POST,
            instance=skill
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Your skill listing has been updated.'
            )

            return redirect(
                'skills:detail',
                pk=skill.pk
            )

    else:

        form = SkillForm(
            instance=skill
        )

    context = {
        'form': form,
        'skill': skill,
        'page_title': 'Edit Skill',
        'button_text': 'Save Changes'
    }

    return render(
        request,
        'skills/skill_form.html',
        context
    )


@login_required
@require_POST
def skill_delete(request, pk):
    skill = get_object_or_404(
        Skill,
        pk=pk,
        owner=request.user
    )

    skill_title = skill.title

    skill.delete()

    messages.success(
        request,
        f'"{skill_title}" has been deleted successfully.'
    )

    return redirect(
        'skills:my_listings'
    )


@login_required
def my_listings(request):
    skills = Skill.objects.filter(
        owner=request.user
    ).select_related(
        'category'
    ).order_by(
        '-created_at'
    )

    context = {
        'skills': skills
    }

    return render(
        request,
        'skills/my_listings.html',
        context
    )
