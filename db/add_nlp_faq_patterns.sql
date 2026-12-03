USE supportbot_ai;

START TRANSACTION;

INSERT INTO faq_patterns (faq_id, pattern)
SELECT candidate.faq_id, candidate.pattern
FROM (
    SELECT 1 AS faq_id, 'Tell me your store operating schedule' AS pattern
    UNION ALL SELECT 1, 'At what times do you open and close?'
    UNION ALL SELECT 1, 'Is the business open on Saturdays?'
    UNION ALL SELECT 1, 'Are you closed on public holidays?'

    UNION ALL SELECT 2, 'What is the usual shipping turnaround?'
    UNION ALL SELECT 2, 'How many business days should delivery require?'
    UNION ALL SELECT 2, 'What is the expected shipping duration?'
    UNION ALL SELECT 2, 'When is a standard shipment usually delivered?'

    UNION ALL SELECT 3, 'Is my postcode within your service area?'
    UNION ALL SELECT 3, 'Which towns and cities are covered by delivery?'
    UNION ALL SELECT 3, 'Can orders be shipped to my state?'
    UNION ALL SELECT 3, 'Where do you currently offer delivery?'

    UNION ALL SELECT 4, 'Can I settle the bill by bank transfer?'
    UNION ALL SELECT 4, 'Do you accept debit or credit card payments?'
    UNION ALL SELECT 4, 'Is cash on delivery one of your options?'
    UNION ALL SELECT 4, 'Which payment choices are offered at checkout?'

    UNION ALL SELECT 5, 'Where can I browse the items you sell?'
    UNION ALL SELECT 5, 'What goods are available in your store?'
    UNION ALL SELECT 5, 'Can I view your full range of products?'
    UNION ALL SELECT 5, 'Do you have an online product list?'

    UNION ALL SELECT 6, 'Is professional fitting available for purchased items?'
    UNION ALL SELECT 6, 'Can I arrange setup assistance for this product?'
    UNION ALL SELECT 6, 'Do you provide assembly or fitting services?'
    UNION ALL SELECT 6, 'Is there an option to have the product set up?'

    UNION ALL SELECT 7, 'What are the conditions for sending a purchase back?'
    UNION ALL SELECT 7, 'How do I start a return request?'
    UNION ALL SELECT 7, 'What is the allowed period for returning goods?'
    UNION ALL SELECT 7, 'Are returns accepted for unused purchases?'

    UNION ALL SELECT 8, 'What is the turnaround time for a refund?'
    UNION ALL SELECT 8, 'When are approved refunds sent to customers?'
    UNION ALL SELECT 8, 'How long does it take for a refund to reach my account?'
    UNION ALL SELECT 8, 'When should I expect the refunded amount to be credited?'

    UNION ALL SELECT 9, 'Can I check the latest progress of my shipment?'
    UNION ALL SELECT 9, 'Where can I find the tracking information?'
    UNION ALL SELECT 9, 'Has my parcel been dispatched yet?'
    UNION ALL SELECT 9, 'Can you provide the current shipment status?'

    UNION ALL SELECT 10, 'Good afternoon'
    UNION ALL SELECT 10, 'Good evening'
    UNION ALL SELECT 10, 'How is it going?'
    UNION ALL SELECT 10, 'Nice to meet you'

    UNION ALL SELECT 11, 'Could I speak with a customer care representative?'
    UNION ALL SELECT 11, 'Please connect me with a member of your support team'
    UNION ALL SELECT 11, 'Is a live support person available?'
    UNION ALL SELECT 11, 'I need assistance from one of your staff members'

    UNION ALL SELECT 12, 'Can I withdraw an order before it is shipped?'
    UNION ALL SELECT 12, 'What is the process for cancelling a purchase?'
    UNION ALL SELECT 12, 'How can I request an order cancellation?'
    UNION ALL SELECT 12, 'Is it possible to cancel an order that is still processing?'
) AS candidate
WHERE NOT EXISTS (
    SELECT 1
    FROM faq_patterns AS existing
    WHERE existing.faq_id = candidate.faq_id
      AND existing.pattern = candidate.pattern
);

COMMIT;
