"""Search the published Atlas catalog. Never substitute estimated partner quotes."""
from django.db.models import Q
from django.utils import timezone
from ASTRAEUser.models import Deal
from .base import NormalizedResult


def search_all_providers(category: str, q1: str, q2: str, limit: int = 10) -> dict:
    offers = Deal.objects.filter(
        Q(expires_at__isnull=True) | Q(expires_at__gt=timezone.now()),
        category=category, is_active=True, is_demo=False, final_price__gt=0,
    )
    query = (q2 or q1).strip()
    if not query or len(query) > 255:
        return {"results": [], "errors": []}
    offers = offers.filter(Q(title__icontains=query) | Q(description__icontains=query))
    if category == "ride" and q1 and q2:
        offers = offers.filter(Q(title__icontains=q1) | Q(description__icontains=q1))
    results = []
    for offer in offers.order_by("final_price", "pk")[:max(1, min(limit, 50))]:
        price = float(offer.final_price)
        original = max(price, float(offer.original_price))
        results.append(NormalizedResult(
            platform=offer.platform_name, item_title=offer.title, category=offer.category,
            original_price=original, final_price=price, discount=round(original-price, 2),
            savings=round(original-price, 2), rating=float(offer.rating), eta_mins=0,
            cashback=float(offer.cashback), coupon=offer.coupon_code, badge="Catalog",
            metadata={"deal_id": str(offer.pk), "source": "catalog"},
        ).to_dict())
    return {"results": results, "errors": []}
