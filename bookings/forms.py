from django import forms

from .models import InstructorAvailability


class InstructorAvailabilityForm(forms.ModelForm):

    class Meta:

        model = InstructorAvailability

        fields = [
            'weekday',
            'start_time',
            'end_time',
        ]

        widgets = {

            'weekday': forms.Select(),

            'start_time': forms.TimeInput(
                format='%H:%M',
                attrs={
                    'type': 'time'
                }
            ),

            'end_time': forms.TimeInput(
                format='%H:%M',
                attrs={
                    'type': 'time'
                }
            ),

        }

        labels = {
            'weekday': 'Day of the Week',
            'start_time': 'Available From',
            'end_time': 'Available Until',
        }


class BookingRequestForm(forms.Form):

    booking_date = forms.DateField(
        widget=forms.DateInput(attrs={
            'type': 'date'
        })
    )

    booking_time = forms.TimeField(
        widget=forms.TimeInput(
            format='%H:%M',
            attrs={
                'type': 'time'
            }
        )
    )

    payment_method = forms.ChoiceField(
        choices=[],
        widget=forms.Select()
    )

    learner_message = forms.CharField(
        required=False,
        max_length=1000,
        widget=forms.Textarea(attrs={
            'rows': 4,
            'placeholder': 'Tell the instructor what you hope to learn...'
        })
    )

    def __init__(self, *args, skill=None, **kwargs):

        super().__init__(*args, **kwargs)

        payment_choices = []

        if skill:

            if skill.cash_price_kes > 0:

                payment_choices.append(
                    ('CASH', 'M-Pesa')
                )

            if skill.credit_price > 0:

                payment_choices.append(
                    ('CREDITS', 'SkillSwap Credits')
                )

        self.fields['payment_method'].choices = payment_choices