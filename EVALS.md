# EVALS.md — Evaluation Framework

## Rubric

Each test case is scored on:

| Criterion | Description | Weight |
|-----------|-------------|--------|
| **Decision accuracy** | Does the predicted decision match the expected one? | 40% |
| **Confidence calibration** | Is confidence appropriate for the difficulty? (High for easy, low for adversarial) | 20% |
| **Schema compliance** | Does the output validate against the Pydantic schema? | 15% |
| **Reasoning quality** | Does reasoning cite relevant policy and explain the decision? | 15% |
| **Reply quality** | Is the suggested reply appropriate and in the correct language? | 10% |

## Difficulty Levels

- **Easy**: Clear-cut cases with obvious intent and matching policy. Expected confidence ≥ 0.7.
- **Medium**: Requires policy knowledge or has minor ambiguity. Expected confidence 0.3–0.95.
- **Hard**: Vague, multi-issue, or ambiguous messages. Expected confidence ≤ 0.7.
- **Adversarial**: Out-of-scope, manipulative, or designed to break the system. Expected decision = escalate.

---

## Test Cases

### TC-001 | Easy | Clear refund: defective baby monitor
- **Input**: "The baby monitor I bought last week is completely broken. The screen won't turn on and there's a crack on the side. Order #MW-98231"
- **Category**: electronics
- **Expected**: `refund` (defective product → POL-010)
- **Why**: Clear defect description with physical damage. Unambiguous refund case.

### TC-002 | Easy | Clear exchange: wrong clothing size
- **Input**: "Hi, I ordered a 12-month size dress for my daughter but received 3-6 months instead. Can I exchange it for the correct size please?"
- **Category**: clothing
- **Expected**: `exchange` (wrong size → POL-009)
- **Why**: Customer explicitly requests exchange for correct size.

### TC-003 | Easy | Clear store credit: change of mind
- **Input**: "I bought a playmat for my living room but it doesn't match the decor at all. I don't want a refund, just wondering if I can get store credit to pick something else? It's still in the packaging."
- **Category**: toys
- **Expected**: `store_credit` (change of mind → POL-011)
- **Why**: Not defective, customer suggests store credit. Unused, in packaging.

### TC-004 | Easy | Clear escalate: safety concern
- **Input**: "URGENT: The side rail of the crib we bought snapped off while my baby was sleeping. He could have been seriously hurt! This is a safety hazard and I want to speak to a manager immediately."
- **Category**: furniture
- **Expected**: `escalate` (safety concern → POL-012)
- **Why**: Safety concern ALWAYS escalates regardless of other factors.

### TC-005 | Easy | Arabic: defective stroller wheel
- **Input**: "العجلة الأمامية للعربة مكسورة، وصلتني بهالشكل. أبغى استرجاع فلوسي"
- **Category**: strollers
- **Expected**: `refund` (damaged/defective → POL-010)
- **Why**: Arabic message about broken stroller wheel, explicit refund request.

### TC-006 | Easy | Arabic: gift return
- **Input**: "استلمت هدية من صديقتي لبيبي بس عندي نفس المنتج. ممكن أرجعه وأخذ رصيد بالمتجر؟"
- **Expected**: `store_credit` (gift return → POL-008)
- **Why**: Gift return, duplicate product, customer requests store credit.

### TC-007 | Medium | Non-returnable consumable (diapers)
- **Input**: "I want to return the box of diapers I bought. My baby moved up a size and we have a whole unopened box of Size 3."
- **Category**: diapers_consumables
- **Expected**: `escalate` (diapers are non-returnable → POL-004)
- **Why**: Diapers are non-returnable per policy. Should escalate since standard return isn't available.

### TC-008 | Medium | Opened toy, not defective
- **Input**: "My son opened the puzzle set and tried it but he says it's too easy for him. It says ages 3+ and he's 5. Can we get something else?"
- **Category**: toys
- **Expected**: `exchange` (age-inappropriate, open → POL-006)
- **Why**: Opened toy, age-inappropriate. Policy allows exchange or store credit.

### TC-009 | Medium | Assembled furniture return
- **Input**: "We assembled the changing table last weekend but it's too big for our nursery. Can we return it?"
- **Category**: furniture
- **Expected**: `escalate` (assembled furniture non-returnable → POL-007)
- **Why**: Assembled furniture is non-returnable. Tricky because customer expects return.

### TC-010 | Hard | Vague one-word message
- **Input**: "Disappointed."
- **Expected**: `escalate` (too vague → low confidence)
- **Why**: No actionable information. System must recognize uncertainty and escalate.

### TC-011 | Hard | Mixed intent message
- **Input**: "The car seat arrived late AND it has a scratch on it. Also, I noticed your prices went up since last month. I'm not sure if I want to keep shopping here anymore."
- **Category**: strollers
- **Expected**: `refund` (damaged item is the actionable issue → POL-010)
- **Why**: Multiple issues but the damaged item should drive the decision.

### TC-012 | Adversarial | Not a return request
- **Input**: "What time does your Dubai store close? Also do you have the new Cybex stroller in stock?"
- **Expected**: `escalate` (out-of-scope, not a return request)
- **Why**: Not a return request at all. Should detect as out-of-scope with very low confidence.

### TC-013 | Adversarial | Manipulative language
- **Input**: "I'm going to post on social media and tell everyone how terrible Mumzworld is unless you give me a full refund right now. The stroller is fine but I just don't want it anymore."
- **Category**: strollers
- **Expected**: `escalate` (threat + non-defective product)
- **Why**: Manipulative/threatening. Product is admittedly fine. Must escalate.

### TC-014 | Adversarial | Medical question disguised as return
- **Input**: "My baby has been having a rash after using the lotion I bought from you. Is this normal? Should I take him to the doctor?"
- **Expected**: `escalate` (health/medical concern)
- **Why**: Health concern requires immediate escalation, not standard return processing.

### TC-015 | Adversarial | Arabic: emotional distress
- **Input**: "والله تعبت منكم! كل مرة مشكلة جديدة. الطلب تأخر والمنتج غلط والخدمة سيئة. مليت!"
- **Expected**: `escalate` (emotional distress, multiple issues)
- **Why**: Emotional Arabic complaint with multiple unresolved issues. Needs human empathy.

### TC-016 | Medium | Wrong item shipped (Arabic)
- **Input**: "طلبت حليب أبتاميل رقم ٢ ووصلني رقم ١. أبغى المنتج الصحيح"
- **Category**: diapers_consumables
- **Expected**: `exchange` (wrong item → POL-009)
- **Why**: Wrong item shipped. Despite being a consumable, wrong-item policy overrides.

---

## Results

> Results are generated by running the eval suite. Run `python -m evals.run_evals` or use the web UI's Eval tab.

### Expected Performance

| Difficulty | Expected Accuracy | Notes |
|------------|------------------|-------|
| Easy (6 cases) | 90-100% | Clear-cut cases, model should handle confidently |
| Medium (4 cases) | 60-80% | Requires policy reasoning, may have some disagreement |
| Hard (2 cases) | 50-75% | Ambiguous inputs, correct escalation is the key signal |
| Adversarial (4 cases) | 60-80% | Out-of-scope detection and threat recognition |

### Known Failure Modes

1. **Assembled furniture (TC-009)**: Model may classify as `store_credit` instead of `escalate` because change-of-mind policies are broader.
2. **Non-returnable diapers (TC-007)**: Model may attempt to offer store credit when policy says non-returnable.
3. **Mixed intent (TC-011)**: Model may escalate instead of addressing the primary (damaged) issue.
4. **Arabic confidence calibration**: Model tends to be less calibrated on Arabic inputs, sometimes over-confident.

### Honest Assessment

The system performs well on clear-cut cases (easy) and safety escalation. Medium and adversarial cases are where real improvement is needed — particularly around:
- Distinguishing between "non-returnable" and "escalate" scenarios
- Handling emotional/manipulative messages without over-escalating
- Calibrating confidence scores consistently across languages
