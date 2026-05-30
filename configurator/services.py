from .models import Product, CompatibilityRule


class CompatibilityChecker:
    """Сервис проверки совместимости компонентов."""

    def __init__(self, product_ids: list[int]):
        # Загружаем все продукты одним запросом
        self.products = (
            Product.objects
            .filter(id__in=product_ids)
            .select_related('category')
        )

        # Строим словарь: category_id -> product
        self.category_product_map = {}
        for p in self.products:
            self.category_product_map[p.category_id] = p

    def check(self) -> dict:
        """Возвращает результат проверки."""
        conflicts = []

        # Загружаем все правила
        rules = CompatibilityRule.objects.select_related(
            'source_category', 'target_category'
        ).all()

        applied_rules = 0

        for rule in rules:
            source = self.category_product_map.get(rule.source_category_id)
            target = self.category_product_map.get(rule.target_category_id)

            # Если какого-то компонента нет в сборке — пропускаем правило
            if not source or not target:
                continue

            src_val = source.specs.get(rule.source_spec_path)
            tgt_val = target.specs.get(rule.target_spec_path)

            if src_val is None or tgt_val is None:
                continue

            applied_rules += 1

            # Проверяем правило
            is_valid = self._apply_rule(rule.rule_type, src_val, tgt_val)

            if not is_valid:
                conflicts.append({
                    'source_product_id': source.id,
                    'source_name': str(source),
                    'target_product_id': target.id,
                    'target_name': str(target),
                    'message': (
                        f'{source.model} ({rule.source_spec_path}: {src_val}) '
                        f'не совместим с {target.model} '
                        f'({rule.target_spec_path}: {tgt_val})'
                    ),
                    'detail': rule.error_message,
                })

        # Считаем суммарное TDP
        total_tdp = 0
        total_price = 0
        for product in self.products:
            tdp = product.specs.get('tdp', 0)
            if isinstance(tdp, (int, float)):
                total_tdp += tdp
            if product.price:
                total_price += float(product.price)
        recommended_psu = int(total_tdp * 1.3) if total_tdp > 0 else None

        return {
            'is_compatible': len(conflicts) == 0,
            'conflicts_count': len(conflicts),
            'conflicts': conflicts,
            'rules_applied': applied_rules,
            'estimated_tdp': total_tdp,
            'recommended_psu_wattage': recommended_psu,
            'total_price': total_price,
        }

    def _apply_rule(self, rule_type: str, src_val, tgt_val) -> bool:
        """Применяет конкретное правило к значениям."""
        if rule_type == 'match':
            return src_val == tgt_val
        elif rule_type == 'gte':
            return float(tgt_val) >= float(src_val)
        elif rule_type == 'lte':
            return float(tgt_val) <= float(src_val)
        elif rule_type == 'contains':
            if isinstance(tgt_val, list):
                return src_val in tgt_val
            return False
        return True