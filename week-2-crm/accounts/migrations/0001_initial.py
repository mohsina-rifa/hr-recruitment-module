"""Initial schema for AppUser. Migrations are the only schema path (BR1.12)."""

from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="AppUser",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("email", models.CharField(max_length=254, unique=True)),
                ("password_hash", models.CharField(max_length=128)),
                (
                    "role",
                    models.CharField(
                        choices=[("MANAGER", "Manager"), ("SALESPERSON", "Salesperson")],
                        max_length=16,
                    ),
                ),
                ("full_name", models.CharField(max_length=200)),
            ],
            options={
                "ordering": ["id"],
            },
        ),
    ]
