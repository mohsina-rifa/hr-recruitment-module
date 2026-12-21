"""U5: lead_event is append-only in the database (BR5.11; AC5.4.3, AC5.4.4).

A row trigger refuses UPDATE and DELETE on every row. A statement trigger refuses TRUNCATE,
which the row trigger cannot see. The application has no edit path either (BR5.10); the
database is the last guard.
"""

from django.db import migrations

REFUSE_FUNCTION = """
CREATE OR REPLACE FUNCTION lead_event_refuse_change() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'lead_event is append-only: % is refused', TG_OP
        USING ERRCODE = 'restrict_violation';
END;
$$;
"""

ROW_TRIGGER = """
CREATE TRIGGER lead_event_no_row_change
    BEFORE UPDATE OR DELETE ON history_leadevent
    FOR EACH ROW EXECUTE FUNCTION lead_event_refuse_change();
"""

STATEMENT_TRIGGER = """
CREATE TRIGGER lead_event_no_truncate
    BEFORE TRUNCATE ON history_leadevent
    FOR EACH STATEMENT EXECUTE FUNCTION lead_event_refuse_change();
"""


class Migration(migrations.Migration):

    dependencies = [
        ("history", "0002_initial"),
    ]

    operations = [
        migrations.RunSQL(
            sql=REFUSE_FUNCTION,
            reverse_sql="DROP FUNCTION IF EXISTS lead_event_refuse_change();",
        ),
        migrations.RunSQL(
            sql=ROW_TRIGGER,
            reverse_sql="DROP TRIGGER IF EXISTS lead_event_no_row_change ON history_leadevent;",
        ),
        migrations.RunSQL(
            sql=STATEMENT_TRIGGER,
            reverse_sql="DROP TRIGGER IF EXISTS lead_event_no_truncate ON history_leadevent;",
        ),
    ]
