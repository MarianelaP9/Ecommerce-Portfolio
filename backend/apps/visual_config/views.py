from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView

from apps.core.infrastructure.tenant import resolver_tienda
from apps.core.presentation.responses import success_response
from apps.visual_config.models import ConfiguracionVisual
from apps.visual_config.serializers import (
    PlantillaDisponibleSerializer,
    PlantillaSeleccionadaSerializer,
)


PLANTILLAS_DISPONIBLES = [
    {
        "id": "editorial",
        "name": "Plantilla 01 — Studio Pop",
        "description": (
            "Tienda luminosa y modular con escaparate visual, "
            "CTA vibrante y compra rápida."
        ),
        "tags": ["Modular", "Color", "Editorial"],
        "preview": (
            "/demo/product.svg"
            "?w=400&h=250&fit=crop&auto=format"
        ),
    },
    {
        "id": "minimal",
        "name": "Plantilla 02 — Soft Discovery",
        "description": (
            "Estilo Shop con bordes redondeados suaves (28px), "
            "buscador en píldora con acento violeta (#5433eb) "
            "y tarjetas ultra suaves."
        ),
        "tags": ["Pillow-soft", "Shop Violet", "Clean Canvas"],
        "preview": (
            "/demo/product.svg"
            "?w=400&h=250&fit=crop&auto=format"
        ),
    },
    {
        "id": "visual",
        "name": "Plantilla 03 — Velta Editorial",
        "description": (
            "Imágenes a pantalla completa, navegación superpuesta oscura, "
            "bloques de producto con gran protagonismo visual."
        ),
        "tags": ["Oscuro", "Full-bleed", "Editorial"],
        "preview": (
            "/demo/product.svg"
            "?w=400&h=250&fit=crop&auto=format"
        ),
    },
    {
        "id": "catalog",
        "name": "Plantilla 04 — Obsidian Showcase",
        "description": (
            "Vitrina oscura premium, producto protagonista "
            "y acción de compra enfocada."
        ),
        "tags": ["Premium", "Oscuro", "Showcase"],
        "preview": (
            "/demo/product.svg"
            "?w=400&h=250&fit=crop&auto=format"
        ),
    },
]


class PlantillasDisponiblesAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        serializer = PlantillaDisponibleSerializer(
            PLANTILLAS_DISPONIBLES,
            many=True,
        )

        return success_response(
            data=serializer.data,
            mensaje="Plantillas disponibles obtenidas correctamente",
            status=status.HTTP_200_OK,
        )


class LogoNegocioAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        tienda = resolver_tienda(request)

        configuracion = ConfiguracionVisual.objects.filter(
            tienda=tienda
        ).first()

        logo_negocio = (
            configuracion.logo_negocio
            if configuracion
            else ""
        )

        return success_response(
            data={
                "logo_negocio": logo_negocio,
            },
            mensaje="Logo del negocio obtenido correctamente",
        )


class PlantillaSeleccionadaAPIView(APIView):
    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return super().get_permissions()

    def get(self, request):
        tienda = resolver_tienda(request)

        configuracion = ConfiguracionVisual.objects.filter(
            tienda=tienda
        ).first()

        plantilla_seleccionada = (
            configuracion.plantilla_seleccionada
            if configuracion
            else ""
        )

        response = success_response(
            data={
                "plantilla_seleccionada": plantilla_seleccionada,
                "tienda_id": tienda.pk,
            },
            mensaje="Plantilla seleccionada obtenida correctamente",
            status=status.HTTP_200_OK,
        )
        response["Cache-Control"] = "no-store"
        return response

    def put(self, request):
        tienda = resolver_tienda(
            request,
            exigir_propietario=True,
        )

        serializer = PlantillaSeleccionadaSerializer(
            data=request.data
        )
        serializer.is_valid(raise_exception=True)

        configuracion, _ = ConfiguracionVisual.objects.get_or_create(
            tienda=tienda
        )

        configuracion.plantilla_seleccionada = (
            serializer.validated_data['plantilla_seleccionada']
        )
        configuracion.save(
            update_fields=['plantilla_seleccionada']
        )

        return success_response(
            data=PlantillaSeleccionadaSerializer(configuracion).data,
            mensaje="Plantilla seleccionada guardada correctamente",
            status=status.HTTP_200_OK,
        )
