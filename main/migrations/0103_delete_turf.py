from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0102_turf'),
    ]

    operations = [
        migrations.DeleteModel(
            name='Turf',
        ),
    ]
