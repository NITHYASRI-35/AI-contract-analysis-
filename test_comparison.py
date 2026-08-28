from app.services.comparison_engine import ClauseSnapshot, _generate_explanation, _compute_significance, _assess_modification_favorability

a = ClauseSnapshot(
    id="1", lineage_id="L1", category="commission_payment", section_number="3.1", title="Payment",
    content="The Client shall pay a 5% commission within 30 days.",
    canonical_content="The Client shall pay a 5% commission within 30 days."
)

b = ClauseSnapshot(
    id="2", lineage_id="L1", category="commission_payment", section_number="3.1", title="Payment",
    content="The Client may pay a 10% commission within 60 days.",
    canonical_content="The Client may pay a 10% commission within 60 days."
)

print("Significance:", _compute_significance(a, b))
print("Favorability:", _assess_modification_favorability(a, b))
print("Explanation:", _generate_explanation(a, b))
