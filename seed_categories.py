from skills.models import Category

categories = {

    "Technology":
        "Programming, software development and IT skills.",

    "Data and Analytics":
        "Data analysis, SQL, statistics and visualization.",

    "Business":
        "Entrepreneurship, accounting and marketing.",

    "Languages":
        "Swahili, English and other language lessons.",

    "Creative Arts":
        "Photography, graphic design and creative skills.",

    "Fashion":
        "Tailoring, sewing and fashion design.",

    "Education":
        "Academic tutoring and professional development.",

    "Personal Development":
        "Communication and personal effectiveness."

}

for name, description in categories.items():
    Category.objects.get_or_create(
        name=name,
        defaults={
            'description': description
        }
    )

print("Skill categories created successfully.")
