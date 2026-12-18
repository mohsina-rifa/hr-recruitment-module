"""US6.2 Warn when the job's terms changed: the salary-range and employment-type differences
between the application's snapshot and the job now, named with both values, stored as
`snapshot_differs`, and repeated on the offer read that the send step shows."""

from offers.tests.support import audit_entries, create_api, read_api, send_api
from offers.tests.test_us6_1_create import CONTRACT_LETTER

SALARY_WARNING = {"field": "salary", "applied": "40,000–60,000", "now": "45,000–65,000"}
TYPE_WARNING = {"field": "employment_type", "applied": "permanent", "now": "contract"}


def _change_job(job, **values):
    for name, value in values.items():
        setattr(job, name, value)
    job.save()


def test_ac6_2_1_a_changed_salary_range_is_warned_about_with_both_ranges(
    recruiter_csrf, applicant, open_job
):
    _change_job(open_job, salary_min=45000, salary_max=65000)

    response = create_api(recruiter_csrf, applicant.id, 50000)

    assert response.status_code == 201, response.content
    body = response.json()
    assert body["warnings"] == [SALARY_WARNING]
    assert body["snapshot_differs"] is True
    assert audit_entries("offer.created")[0].details["snapshot_differs"] is True


def test_ac6_2_1_a_change_of_only_the_maximum_is_a_salary_difference(
    recruiter_csrf, applicant, open_job
):
    _change_job(open_job, salary_max=70000)

    body = create_api(recruiter_csrf, applicant.id, 50000).json()

    assert body["warnings"] == [
        {"field": "salary", "applied": "40,000–60,000", "now": "40,000–70,000"}
    ]


def test_ac6_2_2_a_changed_type_is_warned_about_and_the_letter_uses_contract_clauses(
    recruiter_csrf, applicant, open_job
):
    _change_job(open_job, employment_type="contract")

    body = create_api(recruiter_csrf, applicant.id, 50000).json()

    assert body["warnings"] == [TYPE_WARNING]
    assert body["employment_type"] == "contract"
    assert [clause["title"] for clause in body["clauses"]] == CONTRACT_LETTER


def test_ac6_2_2_both_differences_are_named_salary_first(recruiter_csrf, applicant, open_job):
    _change_job(open_job, salary_min=45000, salary_max=65000, employment_type="contract")

    body = create_api(recruiter_csrf, applicant.id, 50000).json()

    assert body["warnings"] == [SALARY_WARNING, TYPE_WARNING]


def test_ac6_2_3_no_difference_means_no_warning(recruiter_csrf, applicant):
    body = create_api(recruiter_csrf, applicant.id, 50000).json()

    assert (body["warnings"], body["snapshot_differs"]) == ([], False)


def test_ac6_2_4_the_warning_is_shown_again_on_the_offer_read_before_sending(
    recruiter_csrf, applicant, open_job
):
    _change_job(open_job, salary_min=45000, salary_max=65000)
    offer_id = create_api(recruiter_csrf, applicant.id, 50000, "2026-06-28").json()["id"]

    before_send = read_api(recruiter_csrf, offer_id).json()

    assert before_send["warnings"] == [SALARY_WARNING]
    assert before_send["status"] == "draft"
    sent = send_api(recruiter_csrf, offer_id).json()
    assert sent["warnings"] == [SALARY_WARNING]


def test_ac6_2_5_each_warning_names_the_field_and_both_values_so_it_can_be_put_in_words(
    recruiter_csrf, applicant, open_job
):
    _change_job(open_job, salary_min=45000, salary_max=65000, employment_type="contract")

    warnings = create_api(recruiter_csrf, applicant.id, 50000).json()["warnings"]

    for warning in warnings:
        assert set(warning) == {"field", "applied", "now"}
        assert warning["applied"] and warning["now"]
        assert warning["applied"] != warning["now"]
