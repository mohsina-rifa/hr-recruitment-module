"""Make pipeline history append-only inside PostgreSQL itself (FR4.7, BR3.1).

The model refuses edits and deletes, but raw SQL or a future bulk path would go
around it; a trigger is the one place every writer must pass. TRUNCATE is not
covered on purpose: only the test database reset uses it.
"""

from django.db import migrations

CREATE = """
CREATE FUNCTION applications_pipelineevent_refuse_change() RETURNS trigger AS $$
BEGIN
    RAISE EXCEPTION 'Pipeline history is append-only: % refused', TG_OP
        USING ERRCODE = 'restrict_violation';
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER applications_pipelineevent_append_only
    BEFORE UPDATE OR DELETE ON applications_pipelineevent
    FOR EACH ROW EXECUTE FUNCTION applications_pipelineevent_refuse_change();
"""

DROP = """
DROP TRIGGER IF EXISTS applications_pipelineevent_append_only ON applications_pipelineevent;
DROP FUNCTION IF EXISTS applications_pipelineevent_refuse_change();
"""


class Migration(migrations.Migration):
    dependencies = [
        ("applications", "0002_pipeline_event"),
    ]

    operations = [
        migrations.RunSQL(sql=CREATE, reverse_sql=DROP),
    ]
