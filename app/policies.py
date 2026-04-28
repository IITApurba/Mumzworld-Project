"""
Mumzworld Return Policy Knowledge Base.

Simulates a RAG component with keyword-matching retrieval.
In production, this would use a vector DB with embeddings.
"""

from dataclasses import dataclass


@dataclass
class ReturnPolicy:
    id: str
    category: str
    title_en: str
    title_ar: str
    rule_en: str
    rule_ar: str
    keywords: list[str]
    return_window_days: int | None
    eligible_for: list[str]


POLICIES: list[ReturnPolicy] = [
    ReturnPolicy(
        id="POL-001", category="general",
        title_en="Standard Return Policy",
        title_ar="سياسة الإرجاع العامة",
        rule_en="Items can be returned within 15 days of delivery in original packaging, unused and with tags attached. A full refund is issued to the original payment method.",
        rule_ar="يمكن إرجاع المنتجات خلال 15 يومًا من التسليم في عبوتها الأصلية، غير مستخدمة ومع البطاقات مرفقة.",
        keywords=["return", "refund", "send back", "إرجاع", "استرداد"],
        return_window_days=15, eligible_for=["refund", "exchange", "store_credit"],
    ),
    ReturnPolicy(
        id="POL-002", category="electronics",
        title_en="Electronics Return Policy",
        title_ar="سياسة إرجاع الإلكترونيات",
        rule_en="Electronic items must be returned within 7 days. Must be in original sealed packaging. Opened electronics only eligible for exchange if defective.",
        rule_ar="يجب إرجاع الأجهزة الإلكترونية خلال 7 أيام. يجب أن يكون المنتج في عبوته المختومة. المفتوحة مؤهلة للاستبدال فقط إذا معيبة.",
        keywords=["electronic", "monitor", "tablet", "gadget", "battery", "إلكتروني", "شاشة"],
        return_window_days=7, eligible_for=["refund", "exchange"],
    ),
    ReturnPolicy(
        id="POL-003", category="clothing",
        title_en="Clothing & Apparel Return Policy",
        title_ar="سياسة إرجاع الملابس",
        rule_en="Clothing returned within 14 days. Must be unworn, unwashed, with tags. Undergarments/swimwear non-returnable. Wrong size can be exchanged.",
        rule_ar="إرجاع الملابس خلال 14 يومًا. غير ملبوسة وغير مغسولة مع البطاقات. الملابس الداخلية غير قابلة للإرجاع.",
        keywords=["clothing", "dress", "shirt", "size", "fit", "wear", "ملابس", "فستان", "مقاس"],
        return_window_days=14, eligible_for=["refund", "exchange", "store_credit"],
    ),
    ReturnPolicy(
        id="POL-004", category="diapers_consumables",
        title_en="Diapers & Consumables Policy",
        title_ar="سياسة الحفاضات والمستهلكات",
        rule_en="Diapers, wipes, formula are NON-RETURNABLE unless defective or wrong item shipped. Report defects within 48 hours with photos.",
        rule_ar="الحفاضات والمناديل والحليب غير قابلة للإرجاع إلا إذا معيبة أو منتج خاطئ. الإبلاغ خلال 48 ساعة مع صور.",
        keywords=["diaper", "wipe", "formula", "milk", "consumable", "حفاض", "مناديل", "حليب"],
        return_window_days=None, eligible_for=["escalate"],
    ),
    ReturnPolicy(
        id="POL-005", category="strollers",
        title_en="Strollers & Car Seats Return Policy",
        title_ar="سياسة إرجاع عربات الأطفال ومقاعد السيارة",
        rule_en="Strollers/car seats returned within 15 days if unused, original packaging. Assembled items exchange only. Safety defects get immediate full refund.",
        rule_ar="عربات الأطفال/مقاعد السيارة خلال 15 يومًا غير مستخدمة. المجمعة للاستبدال فقط. عيوب السلامة استرداد فوري.",
        keywords=["stroller", "car seat", "pram", "buggy", "عربة", "مقعد سيارة"],
        return_window_days=15, eligible_for=["refund", "exchange"],
    ),
    ReturnPolicy(
        id="POL-006", category="toys",
        title_en="Toys & Games Return Policy",
        title_ar="سياسة إرجاع الألعاب",
        rule_en="Toys returned within 15 days in unopened packaging. Opened toys exchange only if defective. Age-inappropriate purchases eligible for store credit.",
        rule_ar="إرجاع الألعاب خلال 15 يومًا بعبوة غير مفتوحة. المفتوحة للاستبدال فقط إذا معيبة.",
        keywords=["toy", "game", "play", "puzzle", "لعبة", "ألعاب"],
        return_window_days=15, eligible_for=["refund", "exchange", "store_credit"],
    ),
    ReturnPolicy(
        id="POL-007", category="furniture",
        title_en="Nursery Furniture Return Policy",
        title_ar="سياسة إرجاع أثاث غرف الأطفال",
        rule_en="Nursery furniture returned within 15 days if unassembled, original packaging. Assembled furniture non-returnable. Report damage within 24 hours.",
        rule_ar="أثاث الأطفال خلال 15 يومًا غير مجمع. المجمع غير قابل للإرجاع. الإبلاغ عن الضرر خلال 24 ساعة.",
        keywords=["furniture", "crib", "cot", "changing table", "nursery", "أثاث", "سرير"],
        return_window_days=15, eligible_for=["refund", "exchange"],
    ),
    ReturnPolicy(
        id="POL-008", category="gift",
        title_en="Gift Return Policy",
        title_ar="سياسة إرجاع الهدايا",
        rule_en="Gift recipients can return for store credit within 30 days. Gift receipt required. Refund to original payment requires original purchaser.",
        rule_ar="مستلمو الهدايا إرجاع مقابل رصيد متجر خلال 30 يومًا. يتطلب إيصال هدية.",
        keywords=["gift", "present", "هدية", "gifted", "received as gift"],
        return_window_days=30, eligible_for=["store_credit", "exchange"],
    ),
    ReturnPolicy(
        id="POL-009", category="wrong_item",
        title_en="Wrong Item Shipped Policy",
        title_ar="سياسة شحن المنتج الخاطئ",
        rule_en="Wrong item shipped: free return pickup + correct item or full refund. Report within 48 hours with photo.",
        rule_ar="منتج خاطئ: استلام مجاني + المنتج الصحيح أو استرداد كامل. الإبلاغ خلال 48 ساعة مع صورة.",
        keywords=["wrong item", "wrong product", "not what I ordered", "different", "خاطئ", "منتج مختلف"],
        return_window_days=None, eligible_for=["refund", "exchange"],
    ),
    ReturnPolicy(
        id="POL-010", category="damaged_defective",
        title_en="Damaged or Defective Items Policy",
        title_ar="سياسة المنتجات التالفة أو المعيبة",
        rule_en="Damaged/defective items: full refund or exchange regardless of return window. Photo evidence required. Safety defects: stop use, urgent pickup.",
        rule_ar="تالفة/معيبة: استرداد كامل أو استبدال بغض النظر عن الفترة. صور مطلوبة. عيوب السلامة: توقف عن الاستخدام.",
        keywords=["damaged", "broken", "defective", "faulty", "not working", "cracked", "تالف", "مكسور", "معيب"],
        return_window_days=None, eligible_for=["refund", "exchange"],
    ),
    ReturnPolicy(
        id="POL-011", category="change_of_mind",
        title_en="Change of Mind Policy",
        title_ar="سياسة تغيير الرأي",
        rule_en="Change-of-mind returns accepted within 15 days, unused, original packaging. Store credit issued (not refund). Return shipping at customer expense.",
        rule_ar="إرجاع تغيير الرأي خلال 15 يومًا، غير مستخدم. رصيد متجر (ليس استرداد). الشحن على العميل.",
        keywords=["changed mind", "don't want", "don't need", "no longer", "غيرت رأيي", "لا أريد"],
        return_window_days=15, eligible_for=["store_credit", "exchange"],
    ),
    ReturnPolicy(
        id="POL-012", category="safety_concern",
        title_en="Safety Concern Escalation Policy",
        title_ar="سياسة تصعيد مخاوف السلامة",
        rule_en="Safety concerns (choking hazard, toxic materials, electrical malfunction, injury) MUST be escalated immediately. Do NOT process as standard return. Advise customer to stop using product.",
        rule_ar="مخاوف السلامة (اختناق، مواد سامة، عطل كهربائي، إصابة) يجب تصعيدها فورًا. لا تعالج كإرجاع عادي.",
        keywords=["safety", "hazard", "dangerous", "injury", "hurt", "toxic", "choking", "سلامة", "خطر", "خطير"],
        return_window_days=None, eligible_for=["escalate"],
    ),
]


def retrieve_relevant_policies(
    message: str, product_category: str | None = None, max_results: int = 3,
) -> list[ReturnPolicy]:
    """Retrieve most relevant return policies via keyword matching."""
    message_lower = message.lower()
    scored: list[tuple[float, ReturnPolicy]] = []

    for policy in POLICIES:
        score = 0.0
        if product_category and product_category.lower() in policy.category.lower():
            score += 10.0
        for keyword in policy.keywords:
            if keyword.lower() in message_lower:
                score += 2.0
        if policy.category == "safety_concern":
            for word in ["danger", "hurt", "injury", "hazard", "unsafe", "خطر", "إصابة"]:
                if word in message_lower:
                    score += 5.0
        if policy.category == "general" and score == 0:
            score = 0.5
        if score > 0:
            scored.append((score, policy))

    scored.sort(key=lambda x: x[0], reverse=True)
    results = [p for _, p in scored[:max_results]]
    if not results:
        general = next((p for p in POLICIES if p.category == "general"), None)
        if general:
            results = [general]
    return results


def format_policies_for_prompt(policies: list[ReturnPolicy], language: str = "en") -> str:
    """Format retrieved policies for LLM prompt injection."""
    lines = []
    for p in policies:
        if language == "ar":
            lines.append(f"[{p.id}] {p.title_ar}\n   القاعدة: {p.rule_ar}")
        else:
            lines.append(f"[{p.id}] {p.title_en}\n   Rule: {p.rule_en}")
        window = f"{p.return_window_days} days" if p.return_window_days else "Special handling"
        lines.append(f"   Return window: {window}")
        lines.append(f"   Eligible actions: {', '.join(p.eligible_for)}\n")
    return "\n".join(lines)
