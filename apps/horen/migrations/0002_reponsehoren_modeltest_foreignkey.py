import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    """A model test can now be passed by every learner, not only the first one."""

    dependencies = [("Horen", "0001_initial")]

    operations = [
        migrations.AlterField(
            model_name="reponsehoren",
            name="modeltest",
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="Horen.modeltest"),
        ),
    ]
