# cons.md (Template)
List at least 3 concrete limitations and tradeoffs of your approach.
1. LLM reliability and hallucination risk
The low-temperature LLM still produces uncertain rationales when contextual metadata is not full. 
Because the model lacks ground-truth awareness, every ambiguous classification carries risk of false confidence.

2. Static rule thresholds
Confidence thresholds (≥ 0.6 for LLM acceptance) are fixed. 
They work for the provided dataset but may need tuning for other environments or larger inventories.

3. Data quality and corruption risk
Source data may contain noise, manual entry errors, or formatting drift. 
Corrupted rows (truncatedIPs, partial MACs, inconsistent encodings) 
can propagate through early stages before validation catches them. 
While anomalies are logged, undetected noise can still affect downstream classification confidence and LLM reasoning.