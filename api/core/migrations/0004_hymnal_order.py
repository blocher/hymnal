from django.db import migrations, models


def set_initial_order(apps, schema_editor):
    """Set order for existing hymnals: 1982 first, then 1940."""
    Hymnal = apps.get_model("core", "Hymnal")
    for hymnal in Hymnal.objects.all():
        if "1982" in hymnal.name:
            hymnal.order = 0
        elif "1940" in hymnal.name:
            hymnal.order = 1
        else:
            hymnal.order = 99
        hymnal.save()


def reverse_order(apps, schema_editor):
    Hymnal = apps.get_model("core", "Hymnal")
    Hymnal.objects.all().update(order=0)


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0003_fix_cascade_deletes"),
    ]

    operations = [
        migrations.AddField(
            model_name="hymnal",
            name="order",
            field=models.IntegerField(default=0),
        ),
        migrations.RunPython(set_initial_order, reverse_order),
    ]
