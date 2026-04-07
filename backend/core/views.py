from .models import Food, FoodEdit, Favorite, Category, Manufacturer, Review, UserProfile
from .serializers import *
from .permissions import *
from rest_framework import generics, filters, permissions
from django.db.models import Q, TextField
from django.db.models.functions import Cast
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db import transaction
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User

class CategoryListView(generics.ListAPIView):
    """
    获取分类列表 API
    """
    queryset = Category.objects.order_by('id')
    serializer_class = CategoryDisplaySerializer

class CategoryPageView(generics.ListAPIView):
    '''
    分类页面 API，返回某个分类下的食品信息（仅限已审核通过的食品）
    '''
    serializer_class = FoodDisplaySerializer
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['submit_time', 'average_score', 'favorite_count', 'average_price_cny']
    ordering = ['-favorite_count']  # 默认按收藏人数降序排序

    def get_queryset(self):
        category_id = self.kwargs['id']
        return Food.objects.filter(status='approved', category_id=category_id)

class WebsiteInformationView(APIView):
    '''
    网站信息 API，返回总用户数、总食品数、总生产商数、总评论数等统计信息
    '''
    def get(self, request):
        total_users = UserProfile.objects.count()
        total_foods = Food.objects.filter(status='approved').count()
        total_producers = Manufacturer.objects.count()
        total_reviews = Review.objects.count()

        data = {
            'total_users': total_users,
            'total_foods': total_foods,
            'total_producers': total_producers,
            'total_reviews': total_reviews,
        }
        return Response(data)

class ManufacturerCreateView(generics.CreateAPIView):
    """
    创建生产商 API
    """
    serializer_class = ManufacturerCreateSerializer
    permission_classes = [permissions.IsAuthenticated, IsSubmitter] # 必须登录且拥有提交者权限

    def perform_create(self, serializer):
        user = self.request.user
        serializer.save(submitter=user, submit_time=timezone.now(), status='pending')

class ManufacturerEditView(generics.CreateAPIView):
    '''  
    生产商信息编辑 API
    '''
    serializer_class = ManufacturerEditSerializer
    permission_classes = [permissions.IsAuthenticated, IsSubmitter] # 必须登录且拥有提交者权限

    def perform_create(self, serializer):
        user = self.request.user
        
        # 自动绑定提交者信息
        serializer.save(submitter=user, submit_time=timezone.now(), status='pending')

class ManufacturerDetailView(generics.RetrieveAPIView):
    """
    获取单个生产商详情 API
    """
    queryset = Manufacturer.objects.filter(status='approved')
    serializer_class = ManufacturerDisplaySerializer

    lookup_field = 'id'

class ManufacturerSearchView(generics.ListAPIView):
    """
    搜索生产商 API (支持按名称和别名搜索)
    """
    serializer_class = ManufacturerSearchSerializer

    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'another_name']

    ordering_fields = ['submit_time']
    ordering = ['submit_time']  # 默认按提交时间降序排序

    def get_queryset(self):
        return Manufacturer.objects.filter(status='approved')

class FoodSearchView(generics.ListAPIView):
    """
    获取已通过审核的食品列表 API (支持搜索与排序)
    """
    serializer_class = FoodSearchSerializer

    # 搜索和排序引擎
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['submit_time', 'average_score', 'favorite_count', 'average_price_cny']

    ordering = ['-favorite_count']  # 默认按收藏人数降序排序

    # 统一使用 search 参数进行搜索
    def get_queryset(self):
        qs = Food.objects.filter(status='approved')

        # 统一用 search 参数
        keyword = self.request.query_params.get('search', '').strip()
        if keyword:
            qs = qs.annotate(
                tags_text=Cast('common_tags', TextField())
            ).filter(
                Q(name__icontains=keyword) |
                Q(barcode__icontains=keyword) |
                Q(tags_text__icontains=keyword)
            )

        return qs

class FoodDetailView(generics.RetrieveAPIView):
    """
    获取单个食品详情 API
    """
    # 只能查看已审核的食品详情
    queryset = Food.objects.filter(status='approved')
    serializer_class = FoodDisplaySerializer

    lookup_field = 'id'

class FoodReviewListView(generics.ListAPIView):
    '''
    获取食品评论列表 API
    '''
    serializer_class = ReviewDisplaySerializer

    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['submit_time', 'score']
    ordering = ['-submit_time']  # 默认按提交时间降序排序

    def get_queryset(self):
        food_id = self.kwargs['id']
        return Review.objects.filter(food_id=food_id).order_by('-submit_time')

class FoodCreateView(generics.CreateAPIView):
    """
    创建食品信息 API
    """
    serializer_class = FoodCreateSerializer
    permission_classes = [permissions.IsAuthenticated, IsSubmitter] # 必须登录且拥有提交者权限

    def perform_create(self, serializer):
        user = self.request.user
        serializer.save(submitter=user, submit_time=timezone.now(), status='pending')

class FoodEditView(generics.CreateAPIView):
    '''  
    食品信息编辑 API
    '''
    serializer_class = FoodEditSerializer
    permission_classes = [permissions.IsAuthenticated, IsSubmitter] # 必须登录且拥有提交者权限

    def perform_create(self, serializer):
        user = self.request.user
        
        # 自动绑定提交者信息
        serializer.save(submitter=user, submit_time=timezone.now(), status='pending')

class UserProfileView(generics.RetrieveAPIView):
    '''
    用户信息 API
    '''
    queryset = UserProfile.objects.all()
    serializer_class = UserProfileDisplaySerializer
    lookup_field = 'id'

class UserProfileEditView(generics.UpdateAPIView):
    '''
    用户信息编辑 API
    '''
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserProfileEditSerializer

    def get_queryset(self):
        return UserProfile.objects.filter(user=self.request.user)

class UserFavouriteListView(generics.ListAPIView):
    '''
    用户收藏列表 API
    '''
    queryset = Favorite.objects.all()
    serializer_class = FavoritePersonalDisplaySerializer

    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['submit_time']
    ordering = ['-submit_time']  # 默认按提交时间降序排序

    def get_queryset(self):
        user_id = self.kwargs['id']
        return Favorite.objects.filter(user_id=user_id).order_by('-submit_time')
    
class UserReviewOuterListView(generics.ListAPIView):
    '''
    用户评论列表 API(外部访问用)
    '''
    queryset = Review.objects.all()
    serializer_class = ReviewDisplaySerializer

    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['submit_time']
    ordering = ['-submit_time']  # 默认按提交时间降序排序

    def get_queryset(self):
        user_id = self.kwargs['id']
        return Review.objects.filter(user_id=user_id).order_by('-submit_time')
    
class UserReviewPersonalListView(generics.ListAPIView):
    '''
    用户评论列表 API(个人中心用)
    '''
    queryset = Review.objects.all()
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = ReviewPersonalDisplaySerializer

    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['submit_time']
    ordering = ['-submit_time']  # 默认按提交时间降序排序

    def get_queryset(self):
        return Review.objects.filter(user=self.request.user).order_by('-submit_time')
    

class ReviewCreateView(generics.CreateAPIView):
    '''
    创建评论 API
    '''
    serializer_class = ReviewCreateSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        user = self.request.user
        serializer.save(user=user, submit_time=timezone.now())

class ReviewEditView(generics.UpdateAPIView):
    '''
    编辑个人已有评论 API
    '''
    serializer_class = ReviewCreateSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'id'

    def get_queryset(self):
        return Review.objects.filter(user=self.request.user)
    
    def perform_update(self, serializer):
        serializer.save(submit_time=timezone.now())  # 更新提交时间为当前时间

    def update(self, request, *args, **kwargs):
        kwargs['partial'] = True  # 允许部分更新
        return super().update(request, *args, **kwargs)

class ReviewDeleteView(generics.DestroyAPIView):
    '''
    删除个人已有评论 API
    '''
    queryset = Review.objects.all()
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'id'

    def get_queryset(self):
        return Review.objects.filter(user=self.request.user)
    
class BasePersonalPendingListView(generics.ListAPIView):
    """个人待审核列表基类"""
    def get_queryset(self):
        # 动态获取模型并过滤
        return self.model.objects.filter(status='pending', submitter=self.request.user).order_by('-submit_time')
    
class FoodCreatePersonalPendingListView(BasePersonalPendingListView):
    """个人待审核食品列表"""
    model = Food
    serializer_class = FoodCreateDisplaySerializer

class ManufacturerCreatePersonalPendingListView(BasePersonalPendingListView):
    """个人待审核生产商列表"""
    model = Manufacturer
    serializer_class = ManufacturerDisplaySerializer

class FoodEditPersonalPendingListView(BasePersonalPendingListView):
    """个人待审核食品编辑列表"""
    model = FoodEdit
    serializer_class = FoodEditDisplaySerializer

class ManufacturerEditPersonalPendingListView(BasePersonalPendingListView):
    """个人待审核生产商编辑列表"""
    model = ManufacturerEdit
    serializer_class = ManufacturerEditDisplaySerializer

class ReSubmitMixinView(generics.UpdateAPIView):
    '''重新提交 API 基类'''
    permission_classes = [permissions.IsAuthenticated, IsSubmitter]
    lookup_field = 'id'

    def get_queryset(self):
        # 动态根据子类提供的 model 过滤 pending 数据且只能修改自己的提交
        return self.model.objects.filter(status='rejected', submitter=self.request.user)
    
    def perform_update(self, serializer):
        serializer.save(submit_time=timezone.now(), judger=None, status='pending')  # 更新提交时间，重置审核人和状态

    def update(self, request, *args, **kwargs):
        kwargs['partial'] = True  # 允许部分更新
        return super().update(request, *args, **kwargs)
    
class FoodCreateReSubmitView(ReSubmitMixinView):
    '''重新提交食品创建请求'''
    model = Food
    serializer_class = FoodCreateDisplaySerializer

class ManufacturerCreateReSubmitView(ReSubmitMixinView):
    '''重新提交生产商创建请求'''
    model = Manufacturer
    serializer_class = ManufacturerDisplaySerializer

class FoodEditReSubmitView(ReSubmitMixinView):
    '''重新提交食品编辑请求'''
    model = FoodEdit
    serializer_class = FoodEditDisplaySerializer

class ManufacturerEditReSubmitView(ReSubmitMixinView):
    '''重新提交生产商编辑请求'''
    model = ManufacturerEdit
    serializer_class = ManufacturerEditDisplaySerializer
    
class BasePendingListView(generics.ListAPIView):
    """待审核列表基类"""
    def get_queryset(self):
        # 动态获取模型并过滤
        return self.model.objects.filter(status='pending').order_by('-submit_time')
    
class FoodCreatePendingListView(BasePendingListView):
    """待审核食品列表"""
    model = Food
    serializer_class = FoodCreateDisplaySerializer

class ManufacturerCreatePendingListView(BasePendingListView):
    """待审核生产商列表"""
    model = Manufacturer
    serializer_class = ManufacturerDisplaySerializer

class FoodEditPendingListView(BasePendingListView):
    """待审核食品编辑列表"""
    model = FoodEdit
    serializer_class = FoodEditDisplaySerializer

class ManufacturerEditPendingListView(BasePendingListView):
    """待审核生产商编辑列表"""
    model = ManufacturerEdit
    serializer_class = ManufacturerEditDisplaySerializer

class BaseJudgeView(generics.UpdateAPIView):
    """
    审核基类：统一处理状态更新逻辑
    """
    permission_classes = [permissions.IsAuthenticated, IsModerator]
    lookup_field = 'id'

    def get_queryset(self):
        # 动态根据子类提供的 model 过滤 pending 数据
        return self.model.objects.filter(status='pending')

    def perform_update(self, serializer):
        action = self.request.data.get('action')
        new_status = 'approved' if action == 'approve' else 'rejected'
        serializer.save(status=new_status, judger=self.request.user)

class JudgeFoodCreateView(BaseJudgeView):
    '''审核食品创建请求'''
    model = Food
    serializer_class = FoodCreateDisplaySerializer

class JudgeManufacturerCreateView(BaseJudgeView):
    '''审核生产商创建请求'''
    model = Manufacturer
    serializer_class = ManufacturerDisplaySerializer

class JudgeFoodEditView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsModerator]

    def post(self, request, id):
        action = request.data.get('action')

        try:
            # 1. 必须在事务内加锁
            with transaction.atomic():
                # select_for_update() 放在这里，确保锁持有直到事务结束
                edit = FoodEdit.objects.select_for_update().get(id=id, status='pending')
                
                if action == 'approve':
                    food = edit.food
                    # 准备更新的字典
                    update_data = {}
                    fields_to_check = [
                        ('new_name', 'name'), ('new_image', 'image'), 
                        ('new_barcode', 'barcode'), ('new_category', 'category'),
                        ('new_quantity', 'quantity'), ('new_quantity_unit', 'quantity_unit'),
                        ('new_manufacturer', 'manufacturer'),
                        ('new_price_unit', 'price_unit'), 
                        # ... 其他字段
                    ]
                    
                    for edit_field, food_field in fields_to_check:
                        val = getattr(edit, edit_field)
                        if val: # 如果有新值则更新
                            setattr(food, food_field, val)
                            update_data[food_field] = val
                    
                    # 2. 仅更新变动的字段，防止覆盖其他进程的修改
                    if update_data:
                        food.save(update_fields=update_data.keys())
                    
                    edit.status = 'approved'
                else:
                    edit.status = 'rejected'

                edit.judger = request.user
                edit.save() # 此时 edit 也在事务内，安全

        except FoodEdit.DoesNotExist:
            return Response({'detail': '请求不存在、已审核或正在处理中'}, status=404)
        except Exception as error:
            return Response({'detail': '系统错误'}, status=500)

        return Response({'detail': f'操作成功，当前状态：{edit.status}'})
    
class JudgeManufacturerEditView(APIView):
    '''审核生产商编辑请求'''
    permission_classes = [permissions.IsAuthenticated, IsModerator]

    def post(self, request, id):
        action = request.data.get('action')

        try:
            with transaction.atomic():
                edit = ManufacturerEdit.objects.select_for_update().get(id=id, status='pending')
                
                if action == 'approve':
                    manufacturer = edit.manufacturer
                    update_data = {}
                    fields_to_check = [
                        ('new_name', 'name'), 
                        ('new_another_name', 'another_name'),
                        ('new_logo', 'logo'), 
                        ('new_description', 'description'),
                        # ... 其他字段
                    ]
                    
                    for edit_field, model_field in fields_to_check:
                        val = getattr(edit, edit_field)
                        if val:
                            setattr(manufacturer, model_field, val)
                            update_data[model_field] = val
                    
                    if update_data:
                        manufacturer.save(update_fields=update_data.keys())
                    
                    edit.status = 'approved'
                else:
                    edit.status = 'rejected'

                edit.judger = request.user
                edit.save()

        except ManufacturerEdit.DoesNotExist:
            return Response({'detail': '请求不存在、已审核或正在处理中'}, status=404)
        except Exception as error:
            return Response({'detail': '系统错误'}, status=500)

        return Response({'detail': f'操作成功，当前状态：{edit.status}'})
    
class ToggleFavoriteView(APIView):
    '''
    收藏/取消收藏 API
    '''
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, food_id):
        user = request.user
        try:
            favorite = Favorite.objects.get(user=user, food_id=food_id)
            favorite.delete()
            return Response({'detail': '已取消收藏'})
        except Favorite.DoesNotExist:
            Favorite.objects.create(user=user, food_id=food_id, submit_time=timezone.now())
            return Response({'detail': '已添加收藏'})

# --- 身份验证 API ---

class LoginView(APIView):
    '''
    登录 API
    '''
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        # 验证账号密码
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return Response({'detail': '登录成功', 'username': user.username})
        else:
            return Response({'detail': '用户名或密码错误'}, status=400)
        
class LogoutView(APIView):
    '''
    登出 API
    '''
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        logout(request)
        return Response({'detail': '登出成功'})

class RegisterView(APIView):
    '''
    注册 API
    '''
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        if not username or not password:
            return Response({'detail': '用户名和密码不能为空'}, status=400)
        
        if User.objects.filter(username=username).exists():
            return Response({'detail': '用户名已存在'}, status=400)

        user = User.objects.create_user(username=username, password=password)
        login(request, user)
        return Response({'detail': '注册成功', 'username': user.username})