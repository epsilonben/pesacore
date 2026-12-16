"""Non-régression OpenAPI et serializers corrigés."""
import warnings
from io import StringIO

import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command
from rest_framework import status
from rest_framework.test import APIClient

from accounts.models import Permission, Role
from authentication.serializers import UserProfileSerializer
from weighing.models import WeighingWorkflow
from weighing.permission_serializers import PermissionSerializer, RoleSerializer
from weighing.serializers import (
    WeighingWorkflowCreateSerializer,
    WeighingWorkflowListSerializer,
    WeighingWorkflowSerializer,
    WeighingWorkflowUpdateSerializer,
)

User = get_user_model()


@pytest.mark.django_db
def test_workflow_list_serializer_exposes_processus_display():
    workflow = WeighingWorkflow.objects.create(
        code='WF-OPENAPI',
        type_pesee='reception',
        workflow_status='DRAFT',
    )
    data = WeighingWorkflowListSerializer(workflow).data
    assert 'processus_display' in data
    assert data['processus_display'] == 'Standard'
    assert 'processus_display' in WeighingWorkflowListSerializer().fields


@pytest.mark.django_db
def test_workflow_serializers_accept_legacy_lot_alias():
    for serializer_cls in (
        WeighingWorkflowSerializer,
        WeighingWorkflowCreateSerializer,
        WeighingWorkflowUpdateSerializer,
    ):
        serializer = serializer_cls()
        assert 'lot' in serializer.fields

    created = WeighingWorkflowCreateSerializer(data={
        'type_pesee': 'reception',
        'vehicule': 'CI-001',
        'produit': 'Cacao',
        'lot': 'LOT-LEGACY',
    })
    assert created.is_valid(), created.errors
    workflow = created.save()
    assert workflow.numero_lot == 'LOT-LEGACY'

    detail = WeighingWorkflowSerializer(workflow).data
    assert detail['lot'] == 'LOT-LEGACY'
    assert detail['numero_lot'] == 'LOT-LEGACY'

    updated = WeighingWorkflowUpdateSerializer(
        workflow, data={'lot': 'LOT-MAJ'}, partial=True
    )
    assert updated.is_valid(), updated.errors
    workflow = updated.save()
    assert workflow.numero_lot == 'LOT-MAJ'


@pytest.mark.django_db
def test_permission_serializers_match_model_fields():
    permission = Permission.objects.create(
        name='weighing.view',
        display_name='Voir les pesées',
        category='WEIGHING',
        default_access_level='read',
    )
    role = Role.objects.create(name='OPERATOR', description='Opérateur')

    permission_data = PermissionSerializer(permission).data
    assert permission_data['code'] == 'weighing.view'
    assert permission_data['access_level'] == 'read'

    role_data = RoleSerializer(role).data
    assert role_data['display_name'] == 'Operator'
    assert role_data['is_system_role'] is True


def test_user_profile_serializer_uses_project_user_model():
    serializer = UserProfileSerializer()
    assert serializer.Meta.model is User
    assert 'two_factor_status' in serializer.fields


@pytest.mark.django_db
def test_workflow_list_endpoint_returns_processus_display():
    user = User.objects.create_user(
        username='openapi.user',
        email='openapi.user@example.test',
        password='pass-openapi',
        is_staff=True,
        is_superuser=True,
    )
    WeighingWorkflow.objects.create(
        code='WF-LIST',
        type_pesee='reception',
        workflow_status='DRAFT',
        vehicule='CI-OPEN',
        produit='Cacao',
    )

    client = APIClient()
    client.force_authenticate(user=user)
    # Un opérateur plateforme sans en-tête de site conserve le queryset global.
    response = client.get('/api/v1/weighing/workflows/')
    assert response.status_code == status.HTTP_200_OK
    payload = response.data
    results = payload['results'] if isinstance(payload, dict) and 'results' in payload else payload
    assert results
    assert 'processus_display' in results[0]
    assert results[0]['processus_display'] == 'Standard'


@pytest.mark.django_db
def test_spectacular_generation_has_no_errors_or_warnings():
    stdout = StringIO()
    stderr = StringIO()
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')
        call_command(
            'spectacular',
            file='/tmp/pesacore-openapi-test.yml',
            validate=True,
            fail_on_warn=True,
            stdout=stdout,
            stderr=stderr,
        )
    spectacular_warnings = [
        item for item in caught
        if 'Warning' in str(item.message) or 'drf_spectacular' in str(item.message)
    ]
    assert spectacular_warnings == []
