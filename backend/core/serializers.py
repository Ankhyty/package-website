from rest_framework import serializers
from .models import Food, FoodEdit, Favorite, Category, Manufacturer, ManufacturerEdit, Review, UserProfile
from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils import timezone

# 定义一个通用的模型验证混入类，供需要调用模型 clean 方法进行验证的序列化器使用
class ModelCleanMixin:
    def validate(self, attrs):
        model_class = self.Meta.model
        instance = self.instance or model_class()

        for key, value in attrs.items():
            setattr(instance, key, value)

        try:
            instance.clean()
        except DjangoValidationError as error:
            raise serializers.ValidationError(
                getattr(error, "message_dict", {"detail": error.messages})
            )

        return attrs

# 分类展示序列化器
class CategoryDisplaySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name']
        read_only_fields = ['id', 'name']

# 生产商搜索序列化器
class ManufacturerSearchSerializer(serializers.ModelSerializer):
    class Meta:
        model = Manufacturer
        fields = ['id', 'name', 'another_name']
        read_only_fields = ['id', 'name', 'another_name']

# 生产商展示序列化器
class ManufacturerDisplaySerializer(serializers.ModelSerializer):
    class Meta:
        model = Manufacturer
        fields = ['id', 'name','another_name', 'logo', 'description', 'submit_time']
        read_only_fields = ['id', 'name', 'another_name', 'logo', 'description', 'submit_time']

# 生产商创建序列化器
class ManufacturerCreateSerializer(ModelCleanMixin, serializers.ModelSerializer):
    class Meta:
        model = Manufacturer
        fields = ['name', 'another_name', 'logo', 'description']
    
# 生产商创建展示序列化器
class ManufacturerCreateDisplaySerializer(serializers.ModelSerializer):
    class Meta:
        model = Manufacturer
        fields = ['id', 'name', 'another_name', 'logo', 'description', 'submit_time']
        read_only_fields = ['id', 'name', 'another_name', 'logo', 'description', 'submit_time']

    
# 生产商编辑序列化器
class ManufacturerEditSerializer(ModelCleanMixin, serializers.ModelSerializer):

    class Meta:
        model = ManufacturerEdit
        fields = ['manufacturer', 'new_name', 'new_another_name', 'new_logo', 'new_description']

# 生产商编辑展示序列化器
class ManufacturerEditDisplaySerializer(serializers.ModelSerializer):
    old_id = serializers.IntegerField(source='manufacturer.id', read_only=True)

    class Meta:
        model = ManufacturerEdit
        fields = ['id', 'old_id', 'new_name', 'new_another_name', 'new_logo', 'new_description', 'submitter', 'submit_time', 'status']
        read_only_fields = ['id', 'old_id', 'new_name', 'new_another_name', 'new_logo', 'new_description', 'submitter', 'submit_time', 'status']

# 食品类搜索序列化器
class FoodSearchSerializer(serializers.ModelSerializer):
    category = serializers.CharField(source='category.name', read_only=True)
    manufacturer = serializers.CharField(source='manufacturer.name', read_only=True)

    class Meta:
        model = Food
        fields = ['id', 'name', 'image', 'category',  'barcode', 'manufacturer', 'common_tags', 'average_price_cny', 'price_unit', 'average_score', 'favorite_count', 'submit_time']
        read_only_fields = ['id', 'name', 'image', 'category',  'barcode', 'manufacturer', 'common_tags', 'average_price_cny', 'price_unit', 'average_score', 'favorite_count', 'submit_time']

# 食品类展示序列化器
class FoodDisplaySerializer(serializers.ModelSerializer):
    category = serializers.CharField(source='category.name', read_only=True)
    manufacturer = serializers.CharField(source='manufacturer.name', read_only=True)

    class Meta:
        model = Food
        fields = ['id', 'name', 'image', 'category', 'quantity', 'quantity_unit', 'barcode', 'manufacturer', 'common_tags', 'average_price', 'average_price_cny', 'price_unit', 'average_score', 'favorite_count', 'submit_time']
        read_only_fields = ['id', 'name', 'image', 'category', 'quantity', 'quantity_unit', 'barcode', 'manufacturer', 'common_tags', 'average_price', 'average_price_cny', 'price_unit', 'average_score', 'favorite_count', 'submit_time']


# 食品创建序列化器
class FoodCreateSerializer(ModelCleanMixin, serializers.ModelSerializer):
    class Meta:
        model = Food
        fields = ['name', 'image', 'category', 'quantity', 'quantity_unit', 'barcode', 'manufacturer', 'price_unit']

    
# 食品创建展示序列化器
class FoodCreateDisplaySerializer(serializers.ModelSerializer):
    category = serializers.CharField(source='category.name', read_only=True)
    manufacturer = serializers.CharField(source='manufacturer.name', read_only=True)

    class Meta:
        model = Food
        fields = ['id', 'name', 'image', 'category', 'quantity', 'quantity_unit', 'barcode', 'manufacturer', 'price_unit', 'submitter', 'submit_time', 'status']
        read_only_fields = ['id', 'name', 'image', 'category', 'quantity', 'quantity_unit', 'barcode', 'manufacturer', 'price_unit', 'submitter', 'submit_time', 'status']

# 食品编辑序列化器
class FoodEditSerializer(ModelCleanMixin, serializers.ModelSerializer):
    class Meta:
        model = FoodEdit
        fields = ['food', 'new_name', 'new_image', 'new_category', 'new_quantity', 'new_quantity_unit', 'new_barcode', 'new_manufacturer', 'new_price_unit']
    
# 食品编辑展示序列化器
class FoodEditDisplaySerializer(serializers.ModelSerializer):
    food_id = serializers.IntegerField(source='food.id', read_only=True)

    new_category = serializers.CharField(source='new_category.name', read_only=True)
    new_manufacturer = serializers.CharField(source='new_manufacturer.name', read_only=True)

    class Meta:
        model = FoodEdit
        fields = ['id', 'food_id', 'new_name', 'new_image', 'new_category', 'new_quantity', 'new_quantity_unit', 'new_barcode', 'new_manufacturer', 'new_price_unit', 'submitter', 'submit_time', 'status']
        read_only_fields = ['id', 'food_id', 'new_name', 'new_image', 'new_category', 'new_quantity', 'new_quantity_unit', 'new_barcode', 'new_manufacturer', 'new_price_unit', 'submitter', 'submit_time', 'status']

# 评论展示序列化器
class ReviewDisplaySerializer(serializers.ModelSerializer):
    nickname = serializers.CharField(source='user.profile.nickname', read_only=True)
    level = serializers.CharField(source='user.profile.level', read_only=True)
    avatar = serializers.ImageField(source='user.profile.avatar', read_only=True)

    food_name = serializers.CharField(source='food.name', read_only=True)

    class Meta:
        model = Review
        fields = ['id', 'food_name', 'nickname', 'level', 'avatar', 'score', 'content', 'price', 'price_unit', 'tags', 'submit_time']
        read_only_fields = ['id', 'food_name', 'nickname', 'level', 'avatar', 'score', 'content', 'price', 'price_unit', 'tags', 'submit_time']

# 评论个人中心展示序列化器
class ReviewPersonalDisplaySerializer(serializers.ModelSerializer):
    food_name = serializers.CharField(source='food.name', read_only=True)
    food_id = serializers.IntegerField(source='food.id', read_only=True)

    class Meta:
        model = Review
        fields = ['id', 'food_name', 'food_id', 'score', 'content', 'price', 'price_unit', 'tags', 'remark', 'submit_time']
        read_only_fields = ['id', 'food_name', 'food_id', 'score', 'content', 'price', 'price_unit', 'tags', 'remark', 'submit_time']

# 用户资料展示序列化器
class UserProfileDisplaySerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['nickname', 'avatar', 'bio', 'experience_points', 'level']
        read_only_fields = ['nickname', 'avatar', 'bio', 'experience_points', 'level']

# 用户收藏展示序列化器
class FavoritePersonalDisplaySerializer(serializers.ModelSerializer):
    food_name = serializers.CharField(source='food.name', read_only=True)

    class Meta:
        model = Favorite
        fields = ['food_name', 'submit_time']
        read_only_fields = ['food_name', 'submit_time']

# 用户资料编辑序列化器
class UserProfileEditSerializer(ModelCleanMixin, serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['nickname', 'avatar', 'bio']

# 评论创建序列化器
class ReviewCreateSerializer(ModelCleanMixin, serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ['score', 'content', 'price', 'price_unit', 'tags', 'remark']