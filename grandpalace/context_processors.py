from .models import RoomType


def palace_context(request):
    return {
        "palace_room_types": RoomType.objects.filter(is_active=True),
    }
