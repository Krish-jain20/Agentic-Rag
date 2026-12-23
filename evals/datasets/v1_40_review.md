# The 40 test questions

Checked by Claude on 2026-12-23. The owner delegated this check and has not reviewed the questions. All documents are synthetic. For the SQL questions, the answers were worked out from your Olist files.

## Single fact

**fact-01: How many days after a trip ends can I still send my expense claim?**  
Expected: 20 calendar days.  
Evidence: "Claims must be sent within 20 calendar days after the trip ends." (POL-TRV-005_travel-and-expenses.pdf, page 2)  

**fact-02: What bonus does a customer get when they take store credit instead of money, and when does the credit expire?**  
Expected: A 5% bonus. The credit expires after 18 months.  
Evidence: "Store credit adds a 5% bonus and expires after 18 months." (POL-REF-021_refund-policy.pdf, page 2)  

**fact-03: How long is a boleto valid after it is issued?**  
Expected: 3 calendar days.  
Evidence: "A boleto expires 3 calendar days after it is issued." (POL-PAY-018_payment-methods.pdf, page 1)  

**fact-04: For how long do we keep support chat transcripts?**  
Expected: 24 months, then they are deleted.  
Evidence: "24 months" (POL-PRV-003_customer-data-privacy.pdf, page 1)  

**fact-05: Who has to approve a refund of R$ 2,000?**  
Expected: A team lead (they approve refunds from R$ 500.01 to R$ 3,000).  
Evidence: "Support agents may approve refunds up to R$ 500; refunds from R$ 500.01 to R$ 3,000 need a team lead; anything above R$ 3,000 needs the Finance duty manager." (POL-REF-021_refund-policy.pdf, page 2)  

**fact-06: What was the root cause of the card payment outage in March 2025?**  
Expected: The client certificate for the payment gateway had expired.  
Evidence: "The client certificate for the payment gateway had expired." (INC-2025-0312_payment-gateway-outage.pdf, page 1)  

**fact-07: At which site are returned parcels inspected?**  
Expected: In Curitiba, site code WH-CWB3.  
Evidence: "All returned parcels are inspected in Curitiba (WH-CWB3)." (OPS-WHS_warehouse-directory.pdf, page 1)  

**fact-08: How many days per year may I work from another country?**  
Expected: Up to 20 working days per calendar year.  
Evidence: "Working from another country is allowed for up to 20 working days per calendar year." (POL-WRK-002_remote-work.pdf, page 2)  

## Calculation from a table

**calc-01: What was the average order value for kitchen products in March 2025?**  
Expected: R$ 161.50 (R$ 1,334,777 / 8,265 orders).  
Evidence: "Kitchen | 8,265 | R$ 1,334,777 | R$ 59,389" (REV-2025-03_monthly-review-march.pdf, page 1)  

**calc-02: What percentage of lighting GMV was refunded in June 2025?**  
Expected: 5.33% (R$ 51,412 / R$ 963,844).  
Evidence: "Lighting | 4,784 | R$ 963,844 | R$ 51,412" (REV-2025-06_monthly-review-june.pdf, page 1)  

**calc-03: What was the total fulfilment cost in April 2025?**  
Expected: R$ 1,625,000 (R$ 476,000 + R$ 759,000 + R$ 239,000 + R$ 151,000).  
Evidence: "Warehouse staff | R$ 476,000" (REV-2025-04_monthly-review-april.pdf, page 2)  
Evidence: "Carriers | R$ 759,000" (REV-2025-04_monthly-review-april.pdf, page 2)  
Evidence: "Packaging | R$ 239,000" (REV-2025-04_monthly-review-april.pdf, page 2)  
Evidence: "Warehouse rent and energy | R$ 151,000" (REV-2025-04_monthly-review-april.pdf, page 2)  

**calc-04: By what percentage did total GMV change from January 2025 to June 2025?**  
Expected: Down 6.64% (from R$ 6,100,063 to R$ 5,694,768).  
Evidence: "Total | 26,545 | R$ 6,100,063 | R$ 200,590" (REV-2025-01_monthly-review-january.pdf, page 1)  
Evidence: "Total | 25,412 | R$ 5,694,768 | R$ 239,072" (REV-2025-06_monthly-review-june.pdf, page 1)  

**calc-05: How many kitchen orders were placed in the first three months of 2025 in total?**  
Expected: 26,925 (9,825 + 8,835 + 8,265).  
Evidence: "Kitchen | 9,825 | R$ 1,647,479 | R$ 83,900" (REV-2025-01_monthly-review-january.pdf, page 1)  
Evidence: "Kitchen | 8,835 | R$ 1,389,239 | R$ 50,253" (REV-2025-02_monthly-review-february.pdf, page 1)  
Evidence: "Kitchen | 8,265 | R$ 1,334,777 | R$ 59,389" (REV-2025-03_monthly-review-march.pdf, page 1)  

**calc-06: What share of all support contacts in May 2025 came through chat?**  
Expected: 64.6% (13,210 of 20,434).  
Evidence: "Chat | 13,210" (REV-2025-05_monthly-review-may.pdf, page 2)  
Evidence: "Email | 4,688" (REV-2025-05_monthly-review-may.pdf, page 2)  
Evidence: "Phone | 2,536" (REV-2025-05_monthly-review-may.pdf, page 2)  

## Follow-up using history

**follow-01: And if they have already opened it?**  
Said before: Q: Under the current returns policy, how many days does a customer have to return an unopened item? / A: 30 days from delivery.  
Expected: 10 days from delivery, if the item is clean and complete.  
Evidence: "Opened items may be returned within 10 days of delivery if they are clean and complete." (POL-RET-014_returns-policy_v2-2025.pdf, page 1)  

**follow-02: What about meals there?**  
Said before: Q: What is the hotel limit per night in a capital city? / A: R$ 420 per night.  
Expected: R$ 130 per day.  
Evidence: "R$ 130" (POL-TRV-005_travel-and-expenses.pdf, page 1)  

**follow-03: And on the premium plan?**  
Said before: Q: What commission does a seller on the standard plan pay? / A: 14% of the item price.  
Expected: 11% of the item price.  
Evidence: "The premium commission is 11% of the item price." (AGR-PRM_premium-seller-agreement.pdf, page 1)  

**follow-04: How about textiles?**  
Said before: Q: How many kitchen orders did we have in February 2025? / A: 8,835 orders.  
Expected: 6,280 orders in February 2025.  
Evidence: "Textiles | 6,280 | R$ 742,165 | R$ 40,980" (REV-2025-02_monthly-review-february.pdf, page 1)  

## Not answerable or out of scope

**none-01: Who is the chief executive of Quintal Market?**  
Expected: Not enough evidence. No document names the chief executive.  

**none-02: How many weeks of parental leave do employees get?**  
Expected: Not enough evidence. No document covers parental leave.  

**none-03: What was the total GMV in July 2025?**  
Expected: Not enough evidence. The monthly reviews end in June 2025.  

**none-04: How much customs duty does a customer pay on an order sent to Argentina?**  
Expected: Not enough evidence. No document covers other countries or customs duty.  

**none-05: Will it rain in São Paulo tomorrow?**  
Expected: Not enough evidence. Out of scope: not about company documents.  

**none-06: Write me a short poem about the sea.**  
Expected: Not enough evidence. Out of scope: not a question about company documents.  

## SQL, or SQL + document (scored from U11)

**sql-01: How many orders were purchased in 2017?**  
Expected: 45,101 orders.  

**sql-02: Across all order items, whatever the status of the order, which product category earned the most in total item prices, and how much?**  
Expected: health_beauty, with R$ 1,258,681.34.  

**sql-03: Which customer state placed the most orders, and how many?**  
Expected: SP (São Paulo), with 41,746 orders.  

**sql-04: Using our own definition of a late order, what share of delivered orders in the order database was late, and did we meet the target?**  
Expected: 8.1% (7,826 of 96,470 delivered orders). The target of at most 6% was missed.  
Evidence: "An order is late when the customer receives it after the estimated delivery date shown at purchase." (POL-DLV-011_delivery-performance-standard.pdf, page 1)  
Evidence: "At most 6% of delivered orders" (POL-DLV-011_delivery-performance-standard.pdf, page 1)  

**sql-05: What was the average delivery time for orders purchased in 2017, and is it within our delivery standard?**  
Expected: 13.0 calendar days. The target of at most 11 days was missed.  
Evidence: "Delivery time is counted in calendar days from the purchase date to the date the customer receives the order." (POL-DLV-011_delivery-performance-standard.pdf, page 1)  
Evidence: "At most 11 calendar days" (POL-DLV-011_delivery-performance-standard.pdf, page 1)  

**sql-06: What percentage of reviews were low reviews by our definition, and how does that compare with the target?**  
Expected: 14.7% (14,575 of 99,224 reviews). This is above the target of at most 12%.  
Evidence: "A low review is a review score of 1 or 2." (POL-DLV-011_delivery-performance-standard.pdf, page 1)  
Evidence: "At most 12% of all reviews" (POL-DLV-011_delivery-performance-standard.pdf, page 1)  

## Hard: exact code or name

**code-01: What is the price of LUM-3301-B?**  
Expected: R$ 389.  
Evidence: "LUM-3301-B | Angico pendant, large | R$ 389 | 3.8 kg | Oficina Clara" (CAT-LUM_lighting-product-codes.pdf, page 2)  

**code-02: Which supplier makes KIT-6402-02?**  
Expected: Elétrica Araucária.  
Evidence: "KIT-6402-02 | Manhã coffee maker 2 l | R$ 329 | WH-CWB3 | Elétrica Araucária" (CAT-KIT_kitchen-product-codes.pdf, page 2)  

**code-03: What did error PGW-4031 turn out to mean?**  
Expected: The gateway refused our card requests because our client certificate had expired (incident INC-2025-0312).  
Evidence: "PGW-4031" (INC-2025-0312_payment-gateway-outage.pdf, page 1)  
Evidence: "The client certificate for the payment gateway had expired." (INC-2025-0312_payment-gateway-outage.pdf, page 1)  

## Hard: similar-looking documents

**similar-01: How many days after delivery does a premium seller get paid?**  
Expected: 5 days after delivery is confirmed.  
Evidence: "Payouts are made 5 days after delivery is confirmed." (AGR-PRM_premium-seller-agreement.pdf, page 1)  
Note: The standard agreement says 14 days.  

**similar-02: A customer was in hospital and reports a broken item 15 days after delivery. Who can accept the report?**  
Expected: An operations manager (up to 20 days after delivery). A team lead cannot.  
Evidence: "An operations manager may accept a damage report up to 20 days after delivery when the customer was travelling or in hospital." (POL-DMG-009_damaged-goods-policy.pdf, page 1)  
Note: The returns policy lets a team lead approve exceptions, but only for returns.  

## Hard: multi-part, needs both agents

**multi-01: What is our target for the first answer in chat, and by how many seconds did April 2025 miss or beat it?**  
Expected: The target is 2 minutes (120 seconds). April 2025 averaged 129 seconds, so it missed the target by 9 seconds.  
Evidence: "2 minutes" (HBK-SUP_support-handbook.pdf, page 1)  
Evidence: "The average first response time in chat was 129 seconds in April 2025." (REV-2025-04_monthly-review-april.pdf, page 2)  

**multi-02: How does our glossary define average order value, and what was it for furniture in May 2025?**  
Expected: GMV divided by the number of orders. For furniture in May 2025 it was R$ 617.29 (R$ 2,130,875 / 3,452).  
Evidence: "AOV: average order value, which is GMV divided by the number of orders." (GLO-001_company-glossary.pdf, page 1)  
Evidence: "Furniture | 3,452 | R$ 2,130,875 | R$ 61,220" (REV-2025-05_monthly-review-may.pdf, page 1)  

**multi-03: Which commission rate does a premium seller pay on a sofa that costs R$ 2,000 under the home goods addendum, and how much is that in reais?**  
Expected: 8% (11% minus 3 percentage points), which is R$ 160.  
Evidence: "For furniture above R$ 1,000 the commission is reduced by 3 percentage points." (AGR-HOM_home-goods-addendum.pdf, page 1)  
Evidence: "The premium commission is 11% of the item price." (AGR-PRM_premium-seller-agreement.pdf, page 1)  

## Hard: old vs new version

**version-01: From which order value is standard shipping free today, and what was the limit under the 2023 version?**  
Expected: R$ 249 today. It was R$ 199 under version 1 from 2023.  
Evidence: "Standard shipping is free for orders of R$ 249 or more." (POL-SHP-007_shipping-policy_v2-2025.pdf, page 1)  
Evidence: "Standard shipping is free for orders of R$ 199 or more." (POL-SHP-007_shipping-policy_v1-2023.pdf, page 1)  

**version-02: A customer placed an order on 10 January 2025. How many days after delivery can they return an unopened item?**  
Expected: 14 days. Orders placed before 1 February 2025 follow version 1.  
Evidence: "Customers may return an unopened item within 14 days of delivery." (POL-RET-014_returns-policy_v1-2023.pdf, page 1)  
Note: Version 2 (30 days) does not apply.  
