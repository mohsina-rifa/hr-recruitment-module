"""US6.8 View and print the offer letter: the server-rendered letter with the Bangla name, the
salary in BDT, the type, the expiry date in Dhaka and the frozen clauses in order, the print
rules, who may open it, and the 404 page. Also the Offers page, which links to each letter."""

import re
import unicodedata
from pathlib import Path

import pytest
from django.conf import settings

from core.tests.support import assert_error
from offers.tests.support import LATER, create_api, letter_page, make_offer
from offers.tests.test_us6_1_create import PERMANENT_LETTER

DECOMPOSED_NAME = unicodedata.normalize("NFD", "নুসরাত জাহান")


@pytest.fixture
def letter(recruiter_csrf, applicant):
    """A sent offer made through the API, so its clauses are copied from the catalogue."""
    from offers.models import Offer

    offer_id = create_api(recruiter_csrf, applicant.id, 50000, LATER).json()["id"]
    Offer.objects.filter(pk=offer_id).update(status="sent")
    return offer_id


def test_ac6_8_1_the_letter_shows_the_bangla_name_and_every_clause(recruiter_csrf, letter):
    html = letter_page(recruiter_csrf, letter).content.decode()

    assert "নুসরাত জাহান" in html
    assert "আপনি প্রতিষ্ঠানের নিয়ম মেনে দায়িত্ব পালন করবেন।" in html
    assert "অবসর তহবিলে প্রতিষ্ঠান মাসে ১০% জমা দেবে।" in html
    positions = [html.index(title) for title in PERMANENT_LETTER]
    assert positions == sorted(positions)


def test_ac6_8_4_the_letter_shows_the_salary_in_bdt_the_type_and_the_expiry_date_in_dhaka(
    recruiter_csrf, letter
):
    html = letter_page(recruiter_csrf, letter).content.decode()

    assert "50,000 BDT" in html
    assert "Permanent" in html
    assert "28 June 2026 (Dhaka time)" in html


def test_ac6_8_4_a_draft_without_an_expiry_date_says_none_is_set(
    recruiter, recruiter_csrf, applicant
):
    offer = make_offer(applicant, recruiter)

    html = letter_page(recruiter_csrf, offer.id).content.decode()

    assert "No expiry date yet" in html


def test_ac6_8_5_a_signed_in_interviewer_who_opens_the_letter_gets_403(interviewer_client, letter):
    assert letter_page(interviewer_client, letter).status_code == 403


def test_ac6_8_6_a_signed_out_visitor_who_opens_the_letter_is_sent_to_sign_in(client, letter):
    response = letter_page(client, letter)

    assert response.status_code == 302
    assert response["Location"] == f"/login?next=/offers/{letter}/letter"


def test_ac6_8_7_an_offer_id_that_does_not_exist_shows_the_404_page(recruiter_csrf, catalogue):
    response = letter_page(recruiter_csrf, 999999)

    assert response.status_code == 404
    html = response.content.decode()
    assert "Page not found" in html


def test_ac6_8_8_the_whole_letter_is_in_the_page_as_it_arrives_with_no_loading_step(
    recruiter_csrf, letter
):
    html = letter_page(recruiter_csrf, letter).content.decode()

    for title in PERMANENT_LETTER:
        assert title in html
    assert "Loading" not in html
    assert "fetch(" not in html
    assert 'data-testid="offer-letter"' in html


def test_nfr5_31_markup_in_a_clause_is_shown_as_text(recruiter_csrf, applicant, catalogue):
    from offers.models import Clause

    Clause.objects.filter(title="Working hours").update(body="<b>Bold</b> & <script>x()</script>")
    offer_id = create_api(recruiter_csrf, applicant.id, 50000).json()["id"]

    html = letter_page(recruiter_csrf, offer_id).content.decode()

    assert "<script>x()" not in html
    assert "&lt;b&gt;Bold&lt;/b&gt; &amp; &lt;script&gt;x()&lt;/script&gt;" in html


def test_nfr4_6_the_letter_shows_nfc_normalised_bangla_text_and_links_the_bangla_font(
    recruiter_csrf, offer_ready, open_job
):
    applicant = offer_ready(open_job, full_name=DECOMPOSED_NAME)
    offer_id = create_api(recruiter_csrf, applicant.id, 50000).json()["id"]

    html = letter_page(recruiter_csrf, offer_id).content.decode()

    assert unicodedata.normalize("NFC", DECOMPOSED_NAME) in html
    assert 'lang="bn"' in html or 'lang="en"' in html
    assert "/static/css/app.css" in html
    css = Path(settings.BASE_DIR, "static/css/app.css").read_text(encoding="utf-8")
    assert '"Noto Sans Bengali"' in css


def test_ac6_8_2_the_print_rules_hide_the_header_and_everything_marked_no_print():
    css = Path(settings.BASE_DIR, "static/css/app.css").read_text(encoding="utf-8")
    print_rules = re.search(r"@media print \{(.*?)\n\}", css, re.DOTALL)

    assert print_rules, "app.css has no @media print block"
    rules = print_rules.group(1)
    for selector in (".site-header", ".skip-link", ".no-print"):
        assert selector in rules


def test_ac6_8_2_the_letters_navigation_is_marked_no_print(recruiter_csrf, letter):
    html = letter_page(recruiter_csrf, letter).content.decode()

    assert re.search(r'<nav[^>]*class="[^"]*no-print', html)
    assert 'class="site-header"' in html


# The Offers page (W7).


def test_nfr11_10_the_offers_page_lists_the_jobs_offers_with_letter_links_in_the_html(
    recruiter, recruiter_csrf, applicant, open_job
):
    offer = make_offer(applicant, recruiter, "sent")

    response = recruiter_csrf.get("/recruiter/offers", {"job": open_job.id})

    assert response.status_code == 200
    html = response.content.decode()
    assert "নুসরাত জাহান" in html
    assert f"/offers/{offer.id}/letter" in html
    assert "40,000 BDT" in html
    assert 'id="offers-data"' in html


def test_nfr11_10_the_offers_page_shows_its_empty_state_and_a_bad_filter_in_words(
    recruiter_csrf, catalogue
):
    empty = recruiter_csrf.get("/recruiter/offers").content.decode()
    assert "No offers match these filters." in empty

    response = recruiter_csrf.get("/recruiter/offers", {"status": "open"})
    assert response.status_code == 422
    assert "Some filters are not valid" in response.content.decode()


def test_the_recruiter_header_links_to_the_offers_page(recruiter_csrf, catalogue):
    html = recruiter_csrf.get("/recruiter/offers").content.decode()

    assert 'href="/recruiter/offers"' in html
    assert 'aria-current="page">Offers</a>' in html


def test_nfr5_31_markup_in_a_name_is_shown_as_text_on_the_offers_page(
    recruiter, recruiter_csrf, offer_ready, open_job
):
    make_offer(offer_ready(open_job, full_name="<img src=x onerror=alert(1)>"), recruiter)

    html = recruiter_csrf.get("/recruiter/offers").content.decode()

    assert "<img src=x" not in html
    template = Path(settings.BASE_DIR, "templates/recruiter/offers.html").read_text()
    letter = Path(settings.BASE_DIR, "templates/offers/letter.html").read_text()
    for source in (template, letter):
        assert "|safe" not in source
        assert "x-html" not in source


def test_the_offers_list_answer_needs_a_valid_page_on_the_offers_page(recruiter_csrf, catalogue):
    response = recruiter_csrf.get("/recruiter/offers", {"page_size": 0})

    assert response.status_code == 422


def test_an_interviewer_cannot_read_an_offer(interviewer_client, letter):
    assert_error(interviewer_client.get(f"/api/v1/offers/{letter}"), 403, "forbidden")
