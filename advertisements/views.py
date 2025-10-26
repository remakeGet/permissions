from rest_framework.permissions import IsAuthenticated, BasePermission
from rest_framework.viewsets import ModelViewSet
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle
from django_filters.rest_framework import DjangoFilterBackend

from advertisements.models import Advertisement
from advertisements.serializers import AdvertisementSerializer
from advertisements.filters import AdvertisementFilter


class IsOwnerOrReadOnly(BasePermission):
    """Разрешение на изменение/удаление только для владельца объявления."""
    
    def has_object_permission(self, request, view, obj):
        # Разрешаем чтение для всех
        if request.method in ['GET', 'HEAD', 'OPTIONS']:
            return True
        
        # Разрешаем запись только владельцу
        return obj.creator == request.user


class AdvertisementViewSet(ModelViewSet):
    """ViewSet для объявлений."""

    # TODO: настройте ViewSet, укажите атрибуты для кверисета,
    #   сериализаторов и фильтров
    queryset = Advertisement.objects.all().order_by('-created_at')
    serializer_class = AdvertisementSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_class = AdvertisementFilter
    throttle_classes = [AnonRateThrottle, UserRateThrottle]

    def get_permissions(self):
        """Получение прав для действий."""
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [IsAuthenticated(), IsOwnerOrReadOnly()]
        return []

    def perform_create(self, serializer):
        """Создание объявления с текущим пользователем в качестве создателя."""
        serializer.save(creator=self.request.user)

    def get_throttles(self):
        """Настройка throttle лимитов."""
        if self.request.user.is_authenticated:
            # Для авторизованных: 20 запросов в минуту
            self.throttle_classes = [UserRateThrottle]
        else:
            # Для неавторизованных: 10 запросов в минуту  
            self.throttle_classes = [AnonRateThrottle]
        return super().get_throttles()