"""BR9.4, AC1.1.2: the seed adds the clause catalogue (some of it in Bangla) when it is empty,
then moves the seed applicant with a Completed interview to Offer through PipelineService and
creates and sends one offer through OfferService, only when no offer exists. A second run adds,
changes and deletes nothing. The seed message names the offer count."""

from unittest import mock

from applications.services import PipelineService
from interviews.tests.support import THURSDAY_NOON
from offers.services import OfferService

# The `seed` fixture is the interview tests' own: it runs the seed at THURSDAY_NOON.


def _rows():
    from applications.models import Application, PipelineEvent
    from audit.models import AuditEntry
    from interviews.models import Interview
    from jobs.models import Job
    from offers.models import Clause, Offer, OfferClause

    models = (Job, Application, PipelineEvent, Interview, Offer, OfferClause, Clause, AuditEntry)
    return {model.__name__: list(model.objects.order_by("id").values()) for model in models}


def test_ac1_1_2_the_first_seed_adds_the_catalogue_and_sends_one_offer_through_the_services(
    db, seed
):
    from offers.models import Clause, Offer

    with (
        mock.patch.object(PipelineService, "move", wraps=PipelineService.move) as move,
        mock.patch.object(OfferService, "create", wraps=OfferService.create) as create,
        mock.patch.object(OfferService, "send", wraps=OfferService.send) as send,
    ):
        seed()

    assert [call.args[3] for call in move.call_args_list][-1] == "offer"
    assert (create.call_count, send.call_count) == (1, 1)
    [offer] = Offer.objects.select_related("application__job")
    job = offer.application.job
    assert offer.application.email == "arif.seed@example.com"
    assert (offer.status, offer.application.step) == ("sent", "offer")
    assert job.salary_min <= offer.salary <= job.salary_max
    assert offer.expires_on.isoformat() == "2026-07-02"
    assert offer.clauses.count() > 0
    groups = set(Clause.objects.values_list("group", flat=True))
    assert groups == {"common", "permanent", "contract"}
    assert any("ঀ" <= ch <= "৿" for c in Clause.objects.all() for ch in c.title)


def test_br9_4_a_second_seed_adds_changes_and_deletes_nothing(db, seed):
    seed()
    before = _rows()

    seed()

    assert _rows() == before


def test_br9_4_a_database_with_an_offer_gets_no_seed_offer(db, seed, recruiter, open_job):
    from applications.tests.support import make_application
    from offers.models import Offer
    from offers.tests.support import make_offer

    make_offer(make_application(open_job, "offer"), recruiter)

    seed()

    assert Offer.objects.count() == 1


def test_br9_4_an_existing_catalogue_is_left_as_it_is(db, seed):
    from offers.models import Clause

    Clause.objects.create(group="common", title="Own clause", body="Kept.", position=1)

    seed()

    assert list(Clause.objects.values_list("title", flat=True)) == ["Own clause"]


def test_br9_4_no_applicant_at_interview_means_no_seed_offer(db):
    from offers.models import Clause, Offer
    from offers.seed import seed_offers

    assert seed_offers(None, THURSDAY_NOON) == (0, 0)
    assert Offer.objects.count() == 0
    assert Clause.objects.count() > 0


def test_the_seed_message_names_the_offer_count(db, seed):
    first = seed()
    second = seed()

    assert first.strip().endswith("2 interviews and 1 offer added.")
    assert second.strip().endswith("0 interviews and 0 offers added.")
