from django.contrib.postgres.operations import BtreeGistExtension
from django.db import migrations


class Migration(migrations.Migration):
    """Enables btree_gist now so later Units can add their interview clash constraints."""

    initial = True
    dependencies = []
    operations = [BtreeGistExtension()]
