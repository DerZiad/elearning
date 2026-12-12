import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    """A question can now be answered by every learner, not only the first one."""

    dependencies = [("Grammar", "0001_initial")]

    operations = [
        migrations.AlterField(
            model_name="reponse",
            name="ubung",
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="Grammar.ubung"),
        ),
    ]
