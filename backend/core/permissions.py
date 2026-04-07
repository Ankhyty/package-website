from rest_framework.permissions import BasePermission

class IsSubmitter(BasePermission):
    message = "权限不足：需要用户等级大于 4。"

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False

        profile = getattr(user, "profile", None)
        if profile is None:
            return False

        return profile.is_submitter

class IsModerator(BasePermission):
    message = "权限不足：需要管理员权限。"

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False

        profile = getattr(user, "profile", None)
        if profile is None:
            return False

        return profile.is_moderator
    
class IsOwner(BasePermission):
    message = "权限不足：只能操作自己的内容。"

    def has_object_permission(self, request, view, obj):
        user = request.user
        if not user or not user.is_authenticated:
            return False

        profile = getattr(user, "profile", None)
        if profile is None:
            return False

        return obj.user == user