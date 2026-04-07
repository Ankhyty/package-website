from django.urls import path
from .views import (
    CategoryListView,
    CategoryPageView,
    WebsiteInformationView,

    ManufacturerCreateView,
    ManufacturerEditView,
    ManufacturerDetailView,
    ManufacturerSearchView,

    FoodSearchView,
    FoodDetailView,
    FoodReviewListView,
    FoodCreateView,
    FoodEditView,

    UserProfileView,
    UserProfileEditView,
    UserFavouriteListView,
    UserReviewOuterListView,
    UserReviewPersonalListView,

    ReviewCreateView,
    ReviewEditView,
    ReviewDeleteView,

    FoodCreatePersonalPendingListView,
    ManufacturerCreatePersonalPendingListView,
    FoodEditPersonalPendingListView,
    ManufacturerEditPersonalPendingListView,

    FoodCreateReSubmitView,
    ManufacturerCreateReSubmitView,
    FoodEditReSubmitView,
    ManufacturerEditReSubmitView,

    FoodCreatePendingListView,
    ManufacturerCreatePendingListView,
    FoodEditPendingListView,
    ManufacturerEditPendingListView,

    JudgeFoodCreateView,
    JudgeManufacturerCreateView,
    JudgeFoodEditView,
    JudgeManufacturerEditView,

    ToggleFavoriteView,

    LoginView,
    LogoutView,
    RegisterView,
)

urlpatterns = [
# 分类与首页统计
    path("categories/", CategoryListView.as_view(), name="category-list"),
    path("categories/<int:id>/foods/", CategoryPageView.as_view(), name="category-page"),
    path("website/info/", WebsiteInformationView.as_view(), name="website-info"),

    # 生产商
    path("manufacturers/search/", ManufacturerSearchView.as_view(), name="manufacturer-search"),
    path("manufacturers/<int:id>/", ManufacturerDetailView.as_view(), name="manufacturer-detail"),
    path("manufacturers/create/", ManufacturerCreateView.as_view(), name="manufacturer-create"),
    path("manufacturers/edit/", ManufacturerEditView.as_view(), name="manufacturer-edit"),

    # 食品
    path("foods/search/", FoodSearchView.as_view(), name="food-search"),
    path("foods/<int:id>/", FoodDetailView.as_view(), name="food-detail"),
    path("foods/<int:id>/reviews/", FoodReviewListView.as_view(), name="food-review-list"),
    path("foods/create/", FoodCreateView.as_view(), name="food-create"),
    path("foods/edit/", FoodEditView.as_view(), name="food-edit"),

    # 用户资料与用户内容
    path("users/<int:id>/profile/", UserProfileView.as_view(), name="user-profile"),
    path("users/profile/edit/", UserProfileEditView.as_view(), name="user-profile-edit"),
    path("users/<int:id>/favorites/", UserFavouriteListView.as_view(), name="user-favorites"),
    path("users/<int:id>/reviews/outer/", UserReviewOuterListView.as_view(), name="user-reviews-outer"),
    path("users/reviews/personal/", UserReviewPersonalListView.as_view(), name="user-reviews-personal"),

    # 评论
    path("reviews/create/", ReviewCreateView.as_view(), name="review-create"),
    path("reviews/<int:id>/edit/", ReviewEditView.as_view(), name="review-edit"),
    path("reviews/<int:id>/delete/", ReviewDeleteView.as_view(), name="review-delete"),

    # 个人待审核
    path("personal/pending/foods/create/", FoodCreatePersonalPendingListView.as_view(), name="personal-pending-food-create"),
    path("personal/pending/manufacturers/create/", ManufacturerCreatePersonalPendingListView.as_view(), name="personal-pending-manufacturer-create"),
    path("personal/pending/foods/edit/", FoodEditPersonalPendingListView.as_view(), name="personal-pending-food-edit"),
    path("personal/pending/manufacturers/edit/", ManufacturerEditPersonalPendingListView.as_view(), name="personal-pending-manufacturer-edit"),

    # 重新提交
    path("personal/resubmit/foods/create/<int:id>/", FoodCreateReSubmitView.as_view(), name="resubmit-food-create"),
    path("personal/resubmit/manufacturers/create/<int:id>/", ManufacturerCreateReSubmitView.as_view(), name="resubmit-manufacturer-create"),
    path("personal/resubmit/foods/edit/<int:id>/", FoodEditReSubmitView.as_view(), name="resubmit-food-edit"),
    path("personal/resubmit/manufacturers/edit/<int:id>/", ManufacturerEditReSubmitView.as_view(), name="resubmit-manufacturer-edit"),

    # 管理员待审核列表
    path("audit/pending/foods/create/", FoodCreatePendingListView.as_view(), name="audit-pending-food-create"),
    path("audit/pending/manufacturers/create/", ManufacturerCreatePendingListView.as_view(), name="audit-pending-manufacturer-create"),
    path("audit/pending/foods/edit/", FoodEditPendingListView.as_view(), name="audit-pending-food-edit"),
    path("audit/pending/manufacturers/edit/", ManufacturerEditPendingListView.as_view(), name="audit-pending-manufacturer-edit"),

    # 管理员审核操作
    path("audit/judge/foods/create/<int:id>/", JudgeFoodCreateView.as_view(), name="judge-food-create"),
    path("audit/judge/manufacturers/create/<int:id>/", JudgeManufacturerCreateView.as_view(), name="judge-manufacturer-create"),
    path("audit/judge/foods/edit/<int:id>/", JudgeFoodEditView.as_view(), name="judge-food-edit"),
    path("audit/judge/manufacturers/edit/<int:id>/", JudgeManufacturerEditView.as_view(), name="judge-manufacturer-edit"),

    # 收藏
    path("foods/<int:food_id>/favorite/toggle/", ToggleFavoriteView.as_view(), name="toggle-favorite"),

    # 认证
    path("auth/login/", LoginView.as_view(), name="auth-login"),
    path("auth/logout/", LogoutView.as_view(), name="auth-logout"),
    path("auth/register/", RegisterView.as_view(), name="auth-register"),
]