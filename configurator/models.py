from django.db import models

from django.contrib.postgres.indexes import GinIndex

class Category(models.Model):
    """Категории: Процессор, Мат.плата, Видеокарта и т.д."""
    name = models.CharField(max_length=100, verbose_name="Название")
    slug = models.SlugField(unique=True, verbose_name="URL-идентификатор")
    order = models.PositiveIntegerField(default=0, verbose_name="Порядок сортировки")

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"
        ordering = ['order']

    def __str__(self):
        return self.name


class Product(models.Model):
    """Главная модель товара. Характеристики храним в JSON."""
    category = models.ForeignKey(
        Category, 
        on_delete=models.CASCADE, 
        related_name='products',
        verbose_name="Категория"
    )
    manufacturer = models.CharField(max_length=100, verbose_name="Производитель")
    model = models.CharField(max_length=255, db_index=True, verbose_name="Модель")
    price = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        null=True, 
        blank=True,
        verbose_name="Цена"
    )
    
    # КЛЮЧЕВОЕ ПОЛЕ: все характеристики здесь
    # Пример: {"socket": "LGA1700", "cores": 14, "tdp": 125, "memory_type": "DDR5"}
    specs = models.JSONField(default=dict, verbose_name="Характеристики")
    
    image_url = models.URLField(null=True, blank=True, verbose_name="Ссылка на изображение")
    is_available = models.BooleanField(default=True, db_index=True, verbose_name="Доступен")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"
        indexes = [
            # Индекс для быстрого поиска по JSON-полю
            GinIndex(fields=['specs'], name='product_specs_gin'),
        ]

    def __str__(self):
        return f"[{self.category.name}] {self.manufacturer} {self.model}"


class CompatibilityRule(models.Model):
    """Правила проверки совместимости между категориями."""
    class RuleType(models.TextChoices):
        MUST_MATCH = 'match', 'Значения должны совпадать'
        GREATER_OR_EQUAL = 'gte', 'Целевое >= Исходного'
        LESS_OR_EQUAL = 'lte', 'Целевое <= Исходного'
        CONTAINS = 'contains', 'Целевой список содержит исходное значение'

    source_category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='source_rules',
        verbose_name="Исходная категория"
    )
    target_category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='target_rules',
        verbose_name="Целевая категория"
    )
    rule_type = models.CharField(
        max_length=10,
        choices=RuleType.choices,
        verbose_name="Тип правила"
    )
    
    # Пути к полям внутри JSON (например: "socket", "tdp", "length")
    source_spec_path = models.CharField(max_length=100, verbose_name="Путь в JSON источника")
    target_spec_path = models.CharField(max_length=100, verbose_name="Путь в JSON цели")
    
    error_message = models.TextField(verbose_name="Текст ошибки при несовместимости")

    class Meta:
        verbose_name = "Правило совместимости"
        verbose_name_plural = "Правила совместимости"

    def __str__(self):
        return f"{self.source_category} -> {self.target_category}: {self.rule_type}"


class Build(models.Model):
    """Сохраненные сборки пользователей."""
    name = models.CharField(max_length=255, verbose_name="Название сборки")
    description = models.TextField(null=True, blank=True, verbose_name="Описание")
    
    # Храним ID компонентов и их снапшоты
    # Структура: [{"product_id": 1, "category": "cpu", "price_at_save": 25000}, ...]
    components_snapshot = models.JSONField(verbose_name="Снимок компонентов")
    
    total_price = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Итоговая цена")
    is_public = models.BooleanField(default=False, verbose_name="Публичная сборка")
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Сборка"
        verbose_name_plural = "Сборки"

    def __str__(self):
        return self.name