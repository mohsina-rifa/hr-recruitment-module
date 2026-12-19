"""U3 follow-up table, the one-Planned-per-slot index and the terminal-row trigger.

The index key is the Dhaka wall-clock minute of scheduled_at, computed by an IMMUTABLE SQL
function, so two Planned rows of one owner cannot share a Dhaka date and minute (BR3.4, BR3.5).
The trigger refuses any change to a DONE or CANCELLED row (BR3.10, AC3.6.4).
"""

import django.db.models.deletion
import django.utils.timezone
from django.db import migrations, models

DHAKA_SLOT_FUNCTION = """
CREATE OR REPLACE FUNCTION followup_dhaka_slot(ts timestamptz) RETURNS timestamp
LANGUAGE sql IMMUTABLE AS $$
    SELECT date_trunc('minute', (ts AT TIME ZONE 'UTC') + interval '6 hours')
$$;
"""

PARTIAL_UNIQUE_INDEX = """
CREATE UNIQUE INDEX follow_up_one_planned_slot
    ON follow_up (owner_id, followup_dhaka_slot(scheduled_at))
    WHERE status = 'PLANNED';
"""

TERMINAL_LOCK_FUNCTION = """
CREATE OR REPLACE FUNCTION followup_lock_terminal() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF OLD.status IN ('DONE', 'CANCELLED') AND (
        NEW.status IS DISTINCT FROM OLD.status
        OR NEW.scheduled_at IS DISTINCT FROM OLD.scheduled_at
        OR NEW.note IS DISTINCT FROM OLD.note
        OR NEW.outcome IS DISTINCT FROM OLD.outcome
        OR NEW.reason IS DISTINCT FROM OLD.reason
        OR NEW.owner_id IS DISTINCT FROM OLD.owner_id
    ) THEN
        RAISE EXCEPTION 'follow_up % is %: it is locked', OLD.id, OLD.status
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END;
$$;
"""

TERMINAL_LOCK_TRIGGER = """
CREATE TRIGGER follow_up_terminal_lock
    BEFORE UPDATE ON follow_up
    FOR EACH ROW EXECUTE FUNCTION followup_lock_terminal();
"""


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('leads', '0001_initial'),
        ('accounts', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='FollowUp',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('kind', models.CharField(choices=[('CALL', 'Call'), ('MEETING', 'Meeting')], max_length=8)),
                ('status', models.CharField(choices=[('PLANNED', 'Planned'), ('DONE', 'Done'), ('CANCELLED', 'Cancelled')], default='PLANNED', max_length=10)),
                ('scheduled_at', models.DateTimeField()),
                ('note', models.TextField(max_length=1000)),
                ('outcome', models.TextField(blank=True, default='', max_length=1000)),
                ('reason', models.TextField(blank=True, default='', max_length=1000)),
                ('completed_at', models.DateTimeField(blank=True, null=True)),
                ('created_at', models.DateTimeField(default=django.utils.timezone.now)),
                ('lead', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='follow_ups', to='leads.lead')),
                ('owner', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='+', to='accounts.appuser')),
            ],
            options={
                'db_table': 'follow_up',
                'ordering': ['scheduled_at', 'id'],
            },
        ),
        migrations.RunSQL(
            sql=DHAKA_SLOT_FUNCTION,
            reverse_sql="DROP FUNCTION IF EXISTS followup_dhaka_slot(timestamptz);",
        ),
        migrations.RunSQL(
            sql=PARTIAL_UNIQUE_INDEX,
            reverse_sql="DROP INDEX IF EXISTS follow_up_one_planned_slot;",
        ),
        migrations.RunSQL(
            sql=TERMINAL_LOCK_FUNCTION,
            reverse_sql="DROP FUNCTION IF EXISTS followup_lock_terminal();",
        ),
        migrations.RunSQL(
            sql=TERMINAL_LOCK_TRIGGER,
            reverse_sql="DROP TRIGGER IF EXISTS follow_up_terminal_lock ON follow_up;",
        ),
    ]
