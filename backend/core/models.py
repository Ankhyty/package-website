from django.db import models
from django.contrib.auth.models import User
from decimal import Decimal
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.utils import timezone

import math
from .services import convert_currency
from collections import Counter

# 分类类
class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name='分类名', unique=True)

    def __str__(self):
        return self.name
    
# 生产商类
class Manufacturer(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='生产商名')
    another_name = models.CharField(max_length=100, null=True, blank=True, verbose_name='生产商别名')
    logo = models.ImageField(upload_to='manufacturer_logos/', blank=True, verbose_name='生产商logo')
    description = models.CharField(max_length=200, blank=True, verbose_name='生产商简介')
    submitter = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='manufacturer_submitter', verbose_name='提交者')
    submit_time = models.DateTimeField(auto_now_add=True, verbose_name='提交时间')
    judger = models.ForeignKey(User, on_delete=models.SET_NULL, related_name='manufacturer_judger', null=True, blank=True, verbose_name='审核者')
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', '待审核'),
            ('rejected', '已驳回'),
            ('approved', '已通过'),
        ],
        default='pending', verbose_name='审核状态'
    )

    # 数据验证
    def clean(self):
        # 生产商别名不能与生产商名相同，logo最多上传一张图片。
        if self.another_name and self.another_name == self.name:
            raise ValidationError("生产商别名不能与生产商名相同！")
        if self.logo and isinstance(self.logo, list) and len(self.logo) > 1:
            raise ValidationError("生产商logo最多只能上传一张图片！")

    def __str__(self):
        if self.status == 'approved':
            status = '✅已通过'
        elif self.status == 'rejected':
            status = '❌已驳回'
        else:
            status = '⏳待审核'
        return f"{status} {self.name}"

# 生产商修改申请类
class ManufacturerEdit(models.Model):
    manufacturer = models.ForeignKey(Manufacturer, on_delete=models.CASCADE, verbose_name='生产商')
    submitter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='manufacturer_edit_submitter', verbose_name='修改提交者')
    submit_time = models.DateTimeField(auto_now_add=True, verbose_name='修改提交时间')
    judger = models.ForeignKey(User, on_delete=models.SET_NULL, related_name='manufacturer_edit_judger', null=True, blank=True, verbose_name='审核者')
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', '待审核'),
            ('rejected', '已驳回'),
            ('approved', '已通过'),
        ],
        default='pending', verbose_name='审核状态'
    )

    # 修改内容
    new_name = models.CharField(max_length=100, blank=True, verbose_name='新生产商名')
    new_another_name = models.CharField(max_length=100, blank=True, verbose_name='新生产商别名')
    new_logo = models.ImageField(upload_to='manufacturer_edit_logos/', blank=True, verbose_name='新生产商logo')
    new_description = models.CharField(max_length=200, blank=True, verbose_name='新生产商简介')

    # 防止重复
    def clean(self):
        # 检查生产商名
        if self.new_name and Manufacturer.objects.filter(name=self.new_name).exists():
            raise ValidationError('该生产商名已存在于生产商列表中，请修改后再提交。')
        
        # try临时实例进行数据验证
        try:
            temp_manufacturer = Manufacturer(
                name=self.new_name,
                another_name=self.new_another_name,
                logo=self.new_logo
            )
            temp_manufacturer.clean()
        except ValidationError as error:
            raise ValidationError(error.message_dict)

    def __str__(self):
        if self.status == 'approved':
            status = '✅已通过'
        elif self.status == 'rejected':
            status = '❌已驳回'
        else:
            status = '⏳待审核'
        return f"{status} {self.manufacturer.name} 的修改申请"

# 食品类
class Food(models.Model):

    # 净含量单位
    QUANTITY_UNIT_CHOICES = [
        ('g', '克'),
        ('ml', '毫升'),
    ]

    quantity_unit = models.CharField(max_length=8, choices=QUANTITY_UNIT_CHOICES, verbose_name='净含量单位')

    # 价格单位
    PRICE_UNIT_CHOICES = [
        ('CNY', '人民币'),
        ('JPY', '日元'),
        ('USD', '美元'),
        ('AUD', '澳元'),
    ]

    price_unit = models.CharField(max_length=8, choices=PRICE_UNIT_CHOICES, verbose_name='价格单位')

    # 词条属性
    name = models.CharField(max_length=100, verbose_name='食品名称')
    image = models.ImageField(upload_to='food_images/', verbose_name='食品图片')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name='分类')
    quantity = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='净含量数值')
    barcode = models.CharField(max_length=50, verbose_name='条形码', blank=True, unique=True)
    manufacturer = models.ForeignKey(Manufacturer, on_delete=models.CASCADE, verbose_name='生产商')

    common_tags = models.JSONField(default=list, blank=True, null=True, verbose_name='热门标签')

    # 统计数据
    average_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='综合售价数值')

    average_price_cny = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    average_score = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True, verbose_name='综合评分')
    favorite_count = models.IntegerField(default=0, verbose_name='收藏数')

    # 记录提交信息
    submitter = models.ForeignKey(User, on_delete=models.SET_NULL, related_name='food_submitter', null=True, blank=True, verbose_name='提交者')
    submit_time = models.DateTimeField(auto_now_add=True, verbose_name='提交时间')
    judger = models.ForeignKey(User, on_delete=models.SET_NULL, related_name='food_judger', null=True, blank=True, verbose_name='审核者')
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', '待审核'),
            ('rejected', '已驳回'),
            ('approved', '已通过'),
        ],
        default='pending', verbose_name='审核状态'
    )

    # 防止重复
    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['name', 'manufacturer'], name='unique_food_manufacturer')
        ]

    # 在保存前进行数据验证
    def clean(self):
        # 图片至少1张最多5张。净含量数值和净含量单位必须一起填写，净含量单位必须在指定的选项里，价格单位必须在指定的选项里。
        if self.image and isinstance(self.image, list):
            if len(self.image) < 1:
                raise ValidationError('请至少上传一张图片！')
            elif len(self.image) > 5:
                raise ValidationError('最多只能上传五张图片！')
        if (self.quantity is not None and not self.quantity_unit) or (not self.quantity and self.quantity_unit):
            raise ValidationError('净含量数值和净含量单位必须一起填写！')
        if self.quantity_unit and self.quantity_unit not in dict(self.QUANTITY_UNIT_CHOICES):
            raise ValidationError('净含量单位必须在指定的选项里！')
        if self.price_unit and self.price_unit not in dict(self.PRICE_UNIT_CHOICES):
            raise ValidationError('价格单位必须在指定的选项里！')

    def __str__(self):
        # 显示审批状态
        if self.status == 'approved':
            status = '✅已通过'
        elif self.status == 'rejected':
            status = '❌已驳回'
        else:
            status = '⏳待审核'
        return f"{status} {self.name}"

# 食品修改申请类
class FoodEdit(models.Model):
    food = models.ForeignKey(Food, on_delete=models.CASCADE, verbose_name='食品')
    submitter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='food_edit_submitter', verbose_name='修改提交者')
    submit_time = models.DateTimeField(auto_now_add=True, verbose_name='修改提交时间')
    judger = models.ForeignKey(User, on_delete=models.SET_NULL, related_name='food_edit_judger', null=True, blank=True, verbose_name='审核者')
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', '待审核'),
            ('rejected', '已驳回'),
            ('approved', '已通过'),
        ],
        default='pending', verbose_name='审核状态'
    )

    # 修改内容
    new_name = models.CharField(max_length=100, blank=True, verbose_name='新食品名称')
    new_image = models.ImageField(upload_to='food_edit_images/', blank=True, verbose_name='新食品图片')
    new_category = models.ForeignKey(Category, on_delete=models.CASCADE, null=True, blank=True, verbose_name='新分类')
    new_quantity = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name='新净含量数值')
    new_quantity_unit = models.CharField(max_length=8, choices=Food.QUANTITY_UNIT_CHOICES, blank=True, verbose_name='新净含量单位')
    new_barcode = models.CharField(max_length=50, blank=True, verbose_name='新条形码')
    new_manufacturer = models.ForeignKey(Manufacturer, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='新生产商')
    new_price_unit = models.CharField(max_length=8, choices=Food.PRICE_UNIT_CHOICES, blank=True, verbose_name='新价格单位')

    # 防止重复
    def clean(self):
        # 检查条形码
        if self.new_barcode:
            if Food.objects.filter(barcode=self.new_barcode).exists():
                raise ValidationError('该条形码已存在于食品词条中，请修改后再提交。')
        
        # 检查产品名和生产商的组合
        if self.new_name and self.new_manufacturer:
            if Food.objects.filter(name=self.new_name, manufacturer=self.new_manufacturer).exists():
                raise ValidationError('该产品名和生产商的组合已存在于食品词条中，请修改后再提交。')
        
        # try临时实例进行数据验证
        try:
            temp_food = Food(
                name=self.new_name or self.food.name,
                image=self.new_image or self.food.image,
                category=self.new_category or self.food.category,
                quantity=self.new_quantity or self.food.quantity,
                quantity_unit=self.new_quantity_unit or self.food.quantity_unit,
                barcode=self.new_barcode or self.food.barcode,
                manufacturer=self.new_manufacturer or self.food.manufacturer,
                price_unit=self.new_price_unit or self.food.price_unit
            )
            temp_food.clean()
        except ValidationError as error:
            raise ValidationError(error.message_dict)
            
    def __str__(self):
        if self.status == 'approved':
            status = '✅已通过'
        elif self.status == 'rejected':
            status = '❌已驳回'
        elif self.status == 'pending':
            status = '⏳待审核' 
        return f"{status} {self.food.name} 的修改申请"

# 评论类
class Review(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='评论用户')
    food = models.ForeignKey(Food, on_delete=models.CASCADE, verbose_name='评论食品')
    score = models.DecimalField(
        max_digits=3, 
        decimal_places=1, 
        validators=[MinValueValidator(Decimal('0.0')), MaxValueValidator(Decimal('10.0'))], 
        null=True, 
        blank=True,
        verbose_name='评分'
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name='购买价'
    )
    price_unit = models.CharField(max_length=8, choices=Food.PRICE_UNIT_CHOICES, blank=True, verbose_name='价格单位')

    content = models.CharField(max_length=200, verbose_name='评论内容')

    tags = models.JSONField(default=list, null=True, blank=True, verbose_name='评论标签列表')

    remark = models.CharField(max_length=40, blank=True, verbose_name='备注')

    submit_time = models.DateTimeField(auto_now_add=True, verbose_name='评论时间')

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'food'],
                name='unique_review_per_user_food'
            )
        ]

    # tag列表需要在保存前进行清洗，去除空字符串和重复项
    def clean(self):
        # 如果是主楼评论，确保同一用户对同一食品只能有一条主楼评论，而且主楼评论必须有评分，且评分在0.0到10.0之间，以0.1为步长，回复评论则不能有评分、价格单位、tag和备注。如果主楼评论有购买价的话，价格单位必须提供且必须在食品的价格单位列表里，购买价也必须在合理的范围内。评论内容不能为空且不能超过200字，备注不能超过40字。tag列表不能有空字符串且不能有重复项，最多打3个标签，每个标签不超过20个字符。

        if Review.objects.filter(user=self.user, food=self.food).exclude(id=self.id).exists():
            raise ValidationError("您已经对该食品提交过评价了！")
        if self.score is None:
            raise ValidationError("评论必须提供评分！")
        if self.score < 0.0 or self.score > 10.0 or (self.score * 10) % 1 != 0:
            raise ValidationError("评分必须在0.0到10.0之间，且以0.1为步长！")
        if self.price is not None and self.price_unit is None:
            raise ValidationError("如果提供了购买价，价格单位也必须提供！")
        if self.price_unit and self.price_unit not in dict(Food.PRICE_UNIT_CHOICES):
            raise ValidationError("价格单位必须在食品的价格单位列表里！")
        if self.price is not None and (self.price < 0 or self.price > 10000000):
            raise ValidationError("购买价必须在合理的范围内！")
        if self.tags:
            cleaned_tags = list(set([t.strip() for t in self.tags if t.strip()]))
            if len(cleaned_tags) != len(self.tags):
                raise ValidationError("标签列表不能有空字符串且不能有重复项！")
            if len(cleaned_tags) > 3:
                raise ValidationError("标签列表不能超过3个标签！")
            for tag in cleaned_tags:
                if len(tag) > 20:
                    raise ValidationError("每个标签不能超过20个字符！")


    def __str__(self):
        return f"{self.user.username} 回复了 {self.food.name} 的评论"

# 收藏类
class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites', verbose_name='收藏用户')
    food = models.ForeignKey(Food, on_delete=models.CASCADE, verbose_name='收藏食品')
    submit_time = models.DateTimeField(auto_now_add=True, verbose_name='收藏时间')

    class Meta:
        # 同一个用户对同一个食品只能有一条收藏记录
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'food'], 
                name='unique_favorite_per_user'
            )
        ]

    def __str__(self):
        return f"{self.user.username} 收藏了 {self.food.name}"

# 用户信息类
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile', verbose_name='用户')
    avatar = models.ImageField(upload_to='user_avatars/', blank=True, default='user_avatars/default_avatar.png', verbose_name='头像')
    nickname = models.CharField(max_length=50, verbose_name='昵称')
    bio = models.CharField(max_length=200, blank=True, verbose_name='个人简介')
    experience_points = models.IntegerField(default=1, verbose_name='经验值')

    @property
    def level(self):
        '''
        根据经验值计算用户等级
        '''
        return int(math.log(self.experience_points, 5))+1
    
    @property
    def is_submitter(self):
        '''
        判断用户是否有权限提交食品词条，需要等级4以上
        '''
        REQUIRED_LEVEL = 4
        return self.level >= REQUIRED_LEVEL
    
    @property
    def is_moderator(self):
        '''
        判断用户是否有权限审核食品词条，需要等级6以上
        '''
        REQUIRED_LEVEL = 6
        return self.level >= REQUIRED_LEVEL
    
    def clean(self):
        # 头像图片最多1张
        if self.avatar and isinstance(self.avatar, list) and len(self.avatar) > 1:
            raise ValidationError('用户头像最多只能上传一张图片！')

    def __str__(self):
        return f"{self.user.username} 的个人信息"

# --- Django 信号：自动化工作流 ---

# UserProfile 的自动创建和更新
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()

# 评论经验值获取
@receiver(post_save, sender=Review)
def add_experience_on_review(sender, instance, created, **kwargs):
    """
    当有新的 Review 被保存时触发。
    设定规则：每发布一条新评价经验 +5，但每天最多只能通过发评价获得 25 分。
    """
    if created:
        user_profile = instance.user.profile

        # 获取今天的日期
        today = timezone.now().date()

        # 统计该用户今天一共发布了多少条评价
        reviews_today_count = Review.objects.filter(
            user=instance.user, 
            submit_time__date=today
        ).count()

        # 设定每日有效评价的上限
        MAX_REVIEWS_PER_DAY = 5

        # 只有当今天发布的评价数量不超过上限时，才增加经验值
        if reviews_today_count <= MAX_REVIEWS_PER_DAY:
            user_profile.experience_points += 5
            user_profile.save()

# 计算食品的综合评分
@receiver([post_save, post_delete], sender=Review)
def update_food_average_score(sender, instance, **kwargs):
    food = instance.food
    score_list = Review.objects.filter(food=food, score__isnull=False).values_list('score', flat=True)
    if score_list:
        average_score = sum(score_list) / len(score_list)
        food.average_score = round(average_score, 2)

    else:
        food.average_score = 0.00
    
    food.save(update_fields=['average_score'])

# 计算食品的综合售价，自动换算汇率
@receiver([post_save, post_delete], sender=Review)
def update_food_average_price(sender, instance, **kwargs):
    food = instance.food
    price_unit = food.price_unit
    price_list = Review.objects.filter(food=food, price__isnull=False).values_list('price', 'price_unit')
    if price_list:
        converted_price_sum = 0
        converted_price_cny_sum = 0
        for price, unit in price_list:
            if unit and unit != price_unit:
                converted_price_sum += convert_currency(price, unit, price_unit)
            else:
                converted_price_sum += price

            if unit and unit != 'CNY':
                converted_price_cny_sum += convert_currency(price, unit, 'CNY')
            else:
                converted_price_cny_sum += price
        average_price = converted_price_sum / len(price_list)
        average_price_cny = converted_price_cny_sum / len(price_list)
        food.average_price_cny = round(average_price_cny, 2)
        food.average_price = round(average_price, 2)

    else:
        food.average_price = None
        food.average_price_cny = None
    
    food.save(update_fields=['average_price', 'average_price_cny'])

# 监听收藏的创建和删除，更新食品的收藏数
@receiver([post_save, post_delete], sender=Favorite)
def update_food_favorite_count(sender, instance, **kwargs):
    food = instance.food
    favorite_count = Favorite.objects.filter(food=food).count()
    food.favorite_count = favorite_count
    food.save(update_fields=['favorite_count'])

# 更新食品的tags
@receiver([post_save, post_delete], sender=Review)
def update_food_tags(sender, instance, **kwargs):
    food = instance.food
    reviews_with_tags = Review.objects.filter(food=food, tags__isnull=False).values_list('tags', flat=True)

    all_tags = [tag for sublist in reviews_with_tags if sublist for tag in sublist]

    # 统计所有标签的出现次数
    tag_counter = Counter(all_tags).most_common(20)
    food.common_tags = [tag for tag, count in tag_counter]


    food.save(update_fields=['common_tags'])