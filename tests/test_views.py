"""Tests for `hammock.views`."""

import django
from django.conf import settings

if not settings.configured:
    settings.configure(
        SECRET_KEY='test',
        INSTALLED_APPS=['rest_framework'],
        REST_FRAMEWORK={
            'UNAUTHENTICATED_USER': None,
            'DEFAULT_AUTHENTICATION_CLASSES': [],
            'DEFAULT_PERMISSION_CLASSES': [],
        },
    )
    django.setup()

from django.core.exceptions import ValidationError as DjangoValidationError  # noqa: E402
from rest_framework import exceptions  # noqa: E402
from rest_framework.response import Response  # noqa: E402
from rest_framework.test import APIRequestFactory  # noqa: E402

from hammock.views import NonModelAPIView  # noqa: E402


def make_view(exc):
    class View(NonModelAPIView):
        def post(self, request):
            raise exc

    return View.as_view()


def post(exc):
    return make_view(exc)(
        APIRequestFactory().post('/', {}, format='json'))


def test_django_validation_error_with_dict_returns_400():
    response = post(DjangoValidationError({'name': ['Bad name.']}))
    assert response.status_code == 400
    assert response.data == {'name': ['Bad name.']}


def test_django_validation_error_with_message_returns_400():
    response = post(DjangoValidationError('Nope.'))
    assert response.status_code == 400
    assert response.data == ['Nope.']


def test_drf_validation_error_still_returns_400():
    response = post(exceptions.ValidationError({'a': ['bad']}))
    assert response.status_code == 400
    assert isinstance(response, Response)


def test_other_errors_not_swallowed():
    import pytest
    with pytest.raises(RuntimeError):
        post(RuntimeError('boom'))
