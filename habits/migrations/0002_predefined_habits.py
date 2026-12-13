from django.db import migrations

TEMPLATES = [
    {
        "key": "strength-training", "name": "Strength training", "priority": "must", "frequency": "weekly", "target": 3,
        "sample_goal_title": "Keep or improve strength", "position": 1,
        "description": "Muscle-strengthening activity, such as weights, resistance bands or bodyweight work.",
        "evidence": [
            ("WHO 2020 guidelines", "https://www.eurekalert.org/news-releases/515930",
             "Recommend muscle-strengthening activity at moderate or greater intensity on 2 or more days a week for adults.", ""),
            ("Momma et al., British Journal of Sports Medicine, 2022", "https://www.news-medical.net/news/20220301/30-60-minutesweek-of-muscle-strengthening-activities-may-lower-mortality-risk.aspx",
             "A meta-analysis of 16 cohort studies links about 30 to 60 minutes a week to a 10 to 20% lower risk of death.",
             "The studies are observational and rely on self-reported activity."),
            ("What is not known", "", "No cited study tests 3 sessions against 2.", "The target of 3 is a choice above the 2-day minimum."),
        ],
    },
    {
        "key": "mostly-whole-foods", "name": "Mostly whole foods", "priority": "must", "frequency": "daily", "target": 5,
        "sample_goal_title": "Nourishing your body", "position": 2,
        "description": "Whole, minimally processed foods, roughly 80% of the time. You judge it; PrepiBud does not measure it.",
        "evidence": [
            ("Hall et al., Cell Metabolism, 2019", "https://www.nih.gov/news-events/nih-research-matters/eating-highly-processed-foods-linked-weight-gain",
             "In an inpatient trial of 20 adults, an ultra-processed diet led to about 500 more calories a day than a minimally processed one.", ""),
            ("Lane et al., BMJ, 2024", "https://research.bond.edu.au/en/publications/ultra-processed-food-exposure-and-adverse-health-outcomes-umbrell/",
             "An umbrella review links ultra-processed food to many adverse outcomes.", "Mostly with low or very low certainty."),
            ("What is not known", "", "No cited study tests an 80/20 split.", "The ratio is a practical rule of thumb."),
        ],
    },
    {
        "key": "gratefulness", "name": "Gratefulness", "priority": "good", "frequency": "daily", "target": 3,
        "sample_goal_title": "Live happily and in line with your identity", "position": 3,
        "description": "Note a few things you are grateful for. Three is a suggestion, not a requirement.",
        "evidence": [
            ("Cregg and Cheavens, Journal of Happiness Studies, 2021", "https://ideas.repec.org/a/spr/jhappi/v22y2021i1d10.1007_s10902-020-00236-6.html",
             "A meta-analysis of 27 studies (3,675 participants) found a small effect on depression and anxiety symptoms.",
             "It is a wellbeing practice, not a treatment, and should not replace care for those conditions."),
            ("Lyubomirsky et al., 2005", "https://www.apa.org/monitor/oct06/key",
             "In one six-week study of undergraduates, writing down things to be grateful for once a week worked better than three times a week.",
             "The study ran during an exam period."),
        ],
    },
]


def add_templates(apps, schema_editor):
    Template = apps.get_model("habits", "HabitTemplate")
    Evidence = apps.get_model("habits", "HabitEvidence")
    for data in TEMPLATES:
        fields = {k: v for k, v in data.items() if k != "evidence"}
        template, _ = Template.objects.get_or_create(key=fields["key"], defaults=fields)
        if not template.evidence.exists():
            for position, (title, url, summary, limitation) in enumerate(data["evidence"], start=1):
                Evidence.objects.create(template=template, position=position, title=title, url=url, summary=summary, limitation=limitation)


class Migration(migrations.Migration):
    dependencies = [("habits", "0001_initial")]
    operations = [migrations.RunPython(add_templates, migrations.RunPython.noop)]
