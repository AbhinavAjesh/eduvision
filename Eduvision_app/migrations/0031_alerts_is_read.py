# Generated migration to add is_read field to Alerts model

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('Eduvision_app', '0030_alerts'),
    ]

    operations = [
        migrations.AddField(
            model_name='alerts',
            name='is_read',
            field=models.BooleanField(default=False),
        ),
        migrations.AlterModelOptions(
            name='alerts',
            options={'ordering': ['-created_at']},
        ),
    ]
