from rest_framework import generics, status, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema
from core.openapi import PublicFormResponseSerializer

from platformmgmt.permissions import IsPlatformAdmin

from .models import AccessRequest
from .serializers import (
    AccessRequestAdminSerializer,
    AccessRequestCreateSerializer,
    ContactCreateSerializer,
)
from .services import send_access_request_emails
from .throttling import PublicFormThrottle


def _client_ip(request):
    forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
    if forwarded:
        return forwarded.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')


class AccessRequestCreateView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [PublicFormThrottle]
    serializer_class = AccessRequestCreateSerializer

    @extend_schema(
        request=AccessRequestCreateSerializer,
        responses={201: PublicFormResponseSerializer},
        auth=[],
    )
    def post(self, request):
        # Honeypot short-circuit: pretend success without persisting
        if str(request.data.get('website_url') or '').strip():
            return Response(
                {
                    'reference': 'PCA-OK',
                    'status': AccessRequest.Status.NEW,
                    'message': 'Demande enregistrée.',
                },
                status=status.HTTP_201_CREATED,
            )

        serializer = AccessRequestCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        obj = AccessRequest.objects.create(
            **serializer.validated_data,
            source_ip=_client_ip(request),
            user_agent=(request.META.get('HTTP_USER_AGENT') or '')[:1000],
        )
        send_access_request_emails(obj)
        return Response(
            {
                'reference': obj.reference,
                'status': obj.status,
                'message': 'Demande enregistrée. Conservez votre référence pour le suivi.',
            },
            status=status.HTTP_201_CREATED,
        )


class ContactCreateView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [PublicFormThrottle]
    serializer_class = ContactCreateSerializer

    @extend_schema(
        request=ContactCreateSerializer,
        responses={201: PublicFormResponseSerializer},
        auth=[],
    )
    def post(self, request):
        if str(request.data.get('website_url') or '').strip():
            return Response(
                {
                    'reference': 'PCA-OK',
                    'status': AccessRequest.Status.NEW,
                    'message': 'Message enregistré.',
                },
                status=status.HTTP_201_CREATED,
            )

        serializer = ContactCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        obj = AccessRequest.objects.create(
            request_type=AccessRequest.RequestType.CONTACT,
            first_name=data['first_name'],
            last_name=data['last_name'],
            email=data['email'],
            phone=data.get('phone') or '',
            subject=data['subject'],
            need_description=data['message'],
            privacy_accepted=data['privacy_accepted'],
            activities=[],
            source_ip=_client_ip(request),
            user_agent=(request.META.get('HTTP_USER_AGENT') or '')[:1000],
        )
        send_access_request_emails(obj)
        return Response(
            {
                'reference': obj.reference,
                'status': obj.status,
                'message': 'Message enregistré.',
            },
            status=status.HTTP_201_CREATED,
        )


class AccessRequestAdminViewSet(viewsets.ModelViewSet):
    """Consultation et mise à jour des demandes (équipe plateforme)."""

    queryset = AccessRequest.objects.all()
    serializer_class = AccessRequestAdminSerializer
    permission_classes = [IsAuthenticated, IsPlatformAdmin]
    http_method_names = ['get', 'patch', 'head', 'options']
    filterset_fields = ['status', 'request_type']
    search_fields = ['reference', 'email', 'company_name', 'first_name', 'last_name']
    ordering_fields = ['created_at', 'updated_at', 'status']
