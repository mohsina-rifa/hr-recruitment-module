"""The offer endpoints (contract C1, u6-offers): an application's offers and creating one; the
Offers list; one offer, its expiry date, sending, the response and withdrawing; and the
read-only clause catalogue. No endpoint deletes an offer or changes a clause (405)."""

from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView

from applications import selectors as application_selectors
from core import time as clock
from core.auth import IsRecruiter, RefusalLogged, RoleBeforeCsrf
from core.pagination import paginate_or_first
from core.schema import error_responses
from offers import selectors
from offers.models import Offer
from offers.serializers import (
    ClauseListSerializer,
    ClauseSerializer,
    OfferChangeSerializer,
    OfferCreateSerializer,
    OfferPageSerializer,
    OfferResponseSerializer,
    OfferSerializer,
    OfferWithdrawSerializer,
    parse_offer_query,
)
from offers.services import (
    CREATE_EVENT,
    RESPOND_EVENT,
    SEND_EVENT,
    UPDATE_EVENT,
    WITHDRAW_EVENT,
    OfferService,
    log_event,
)

PAGE_PARAMETERS = [
    OpenApiParameter("page", int, description="Page number, from 1"),
    OpenApiParameter("page_size", int, description="Offers per page, 1 to 100 (default 20)"),
]
LIST_PARAMETERS = [
    OpenApiParameter("job", int, description="Only this job's offers"),
    OpenApiParameter(
        "status", str, enum=Offer.Status.values, description="Only offers shown in this status"
    ),
    *PAGE_PARAMETERS,
]
WRITE_ERRORS = error_responses(401, 403, 404, 409, 422)


def offer_answer(offer: Offer, now) -> dict:
    """The offer as every answer shows it, read again with its application, job and clauses."""
    return OfferSerializer(selectors.get_offer(offer.id), context={"now": now}).data


def offer_page(rows, params, now) -> dict:
    """One page of offers as the API writes it; a page past the end shows page 1."""
    page = paginate_or_first(rows, params)
    results = OfferSerializer(page["results"], many=True, context={"now": now}).data
    return {**page, "results": results}


class OfferRefusalLogged(RefusalLogged):
    def log_refusal(self, event: str, result: str, request) -> None:
        ids = {"offer_id": self.kwargs.get("offer_id"), "actor_id": request.user.id}
        if "application_id" in self.kwargs:
            ids["application_id"] = self.kwargs["application_id"]
        log_event(event, result, ids)


class ApplicationOfferListView(OfferRefusalLogged, RoleBeforeCsrf, APIView):
    log_events = {"POST": CREATE_EVENT}

    @extend_schema(
        operation_id="application_offers_list",
        parameters=PAGE_PARAMETERS,
        responses={200: OfferPageSerializer, **error_responses(401, 403, 404, 422)},
    )
    def get(self, request, application_id):
        application_selectors.job_id_of(application_id)
        rows = selectors.for_application(application_id)
        return Response(offer_page(rows, request.query_params, clock.now_utc()))

    @extend_schema(
        operation_id="application_offers_create",
        request=OfferCreateSerializer,
        responses={201: OfferSerializer, **WRITE_ERRORS},
    )
    def post(self, request, application_id):
        now = clock.now_utc()
        offer = OfferService.create(application_id, request.user, now, request.data)
        return Response(offer_answer(offer, now), status=201)


class OfferListView(APIView):
    permission_classes = [IsRecruiter]

    @extend_schema(
        operation_id="offers_list",
        parameters=LIST_PARAMETERS,
        responses={200: OfferPageSerializer, **error_responses(401, 403, 422)},
    )
    def get(self, request):
        query = parse_offer_query(request.query_params)
        now = clock.now_utc()
        rows = selectors.for_job(query.get("job"), query.get("status"), now)
        return Response(offer_page(rows, request.query_params, now))


class OfferDetailView(OfferRefusalLogged, RoleBeforeCsrf, APIView):
    log_events = {"PATCH": UPDATE_EVENT}

    @extend_schema(
        operation_id="offers_read",
        responses={200: OfferSerializer, **error_responses(401, 403, 404)},
    )
    def get(self, request, offer_id):
        offer = selectors.get_offer(offer_id)
        return Response(OfferSerializer(offer, context={"now": clock.now_utc()}).data)

    @extend_schema(
        operation_id="offers_update",
        request=OfferChangeSerializer,
        responses={200: OfferSerializer, **WRITE_ERRORS},
    )
    def patch(self, request, offer_id):
        now = clock.now_utc()
        offer = OfferService.update_expiry(offer_id, request.user, now, request.data)
        return Response(offer_answer(offer, now))


class OfferSendView(OfferRefusalLogged, RoleBeforeCsrf, APIView):
    log_events = {"POST": SEND_EVENT}

    @extend_schema(
        operation_id="offers_send",
        request=None,
        responses={200: OfferSerializer, **WRITE_ERRORS},
    )
    def post(self, request, offer_id):
        now = clock.now_utc()
        offer = OfferService.send(offer_id, request.user, now)
        return Response(offer_answer(offer, now))


class OfferResponseView(OfferRefusalLogged, RoleBeforeCsrf, APIView):
    log_events = {"POST": RESPOND_EVENT}

    @extend_schema(
        operation_id="offers_respond",
        request=OfferResponseSerializer,
        responses={200: OfferSerializer, **WRITE_ERRORS},
    )
    def post(self, request, offer_id):
        now = clock.now_utc()
        offer = OfferService.respond(offer_id, request.user, now, request.data)
        return Response(offer_answer(offer, now))


class OfferWithdrawView(OfferRefusalLogged, RoleBeforeCsrf, APIView):
    log_events = {"POST": WITHDRAW_EVENT}

    @extend_schema(
        operation_id="offers_withdraw",
        request=OfferWithdrawSerializer,
        responses={200: OfferSerializer, **WRITE_ERRORS},
    )
    def post(self, request, offer_id):
        now = clock.now_utc()
        offer = OfferService.withdraw(offer_id, request.user, now, request.data)
        return Response(offer_answer(offer, now))


class ClauseListView(APIView):
    """The catalogue is seeded only: it is read here and changed nowhere (NFR5.32)."""

    permission_classes = [IsRecruiter]

    @extend_schema(
        operation_id="clauses_list",
        responses={200: ClauseListSerializer, **error_responses(401, 403)},
    )
    def get(self, request):
        return Response({"results": ClauseSerializer(selectors.catalogue(), many=True).data})
