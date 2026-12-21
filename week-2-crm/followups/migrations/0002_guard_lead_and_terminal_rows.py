"""U5: the follow_up guard refuses a change to lead_id on every row, and to completed_at on
terminal rows (BR5.12; correction from the U3 review).

Only the trigger function is replaced; the trigger from 0001 keeps its name and binding.
"""

from django.db import migrations

GUARD_FUNCTION = """
CREATE OR REPLACE FUNCTION followup_lock_terminal() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.lead_id IS DISTINCT FROM OLD.lead_id THEN
        RAISE EXCEPTION 'follow_up % cannot move to another lead', OLD.id
            USING ERRCODE = 'check_violation';
    END IF;
    IF OLD.status IN ('DONE', 'CANCELLED') AND (
        NEW.status IS DISTINCT FROM OLD.status
        OR NEW.scheduled_at IS DISTINCT FROM OLD.scheduled_at
        OR NEW.note IS DISTINCT FROM OLD.note
        OR NEW.outcome IS DISTINCT FROM OLD.outcome
        OR NEW.reason IS DISTINCT FROM OLD.reason
        OR NEW.completed_at IS DISTINCT FROM OLD.completed_at
        OR NEW.owner_id IS DISTINCT FROM OLD.owner_id
    ) THEN
        RAISE EXCEPTION 'follow_up % is %: it is locked', OLD.id, OLD.status
            USING ERRCODE = 'check_violation';
    END IF;
    RETURN NEW;
END;
$$;
"""

PREVIOUS_FUNCTION = """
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


class Migration(migrations.Migration):

    dependencies = [
        ("followups", "0001_initial"),
    ]

    operations = [
        migrations.RunSQL(sql=GUARD_FUNCTION, reverse_sql=PREVIOUS_FUNCTION),
    ]
