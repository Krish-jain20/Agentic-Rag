"""Source text of the synthetic documents for the fictional company Quintal Market.

Markup, kept tiny on purpose:
  "# x"          heading
  "- x"          bullet
  "| a | b |"    table row (first row of a block is the header)
  "---"          new page
  "[[id|text]]"  a planted fact. The marker is removed; the fact goes to facts.yaml
Monthly reviews are built in reviews.py, because their numbers come from a seeded generator.
"""

DOCS: dict[str, tuple[str, str]] = {}

DOCS["POL-RET-014_returns-policy_v1-2023"] = (
    "Returns Policy POL-RET-014, version 1 (2023)",
    """
# Status of this document
Policy ID: POL-RET-014. Version 1. Effective from 1 March 2023. Owner: Customer Operations.
[[ret_v1_status|This version was replaced by version 2 on 1 February 2025 and is kept for orders placed before that date.]]
# 1. Purpose
This policy explains when a customer may send back an item bought on Quintal Market, who pays for the return, and how staff must handle the request. It applies to marketplace orders and to items sold directly by Quintal Market.
# 2. Return window
[[ret_v1_window|Customers may return an unopened item within 14 days of delivery.]] The window starts on the day after the carrier records the delivery. Weekends and public holidays count. A request sent on the last day is accepted even if the parcel arrives at our warehouse later.
Opened items are accepted only when the item does not match its description. The customer must explain the difference in the request form and add at least one photo.
# 3. Condition of the item
The item must be complete, with its manuals, cables and inner packaging. Staff at the returns desk check the serial number against the order. If parts are missing, the desk opens a case with the customer and waits five working days for an answer before the item is sent back.
---
# 4. Who pays for the return
[[ret_v1_fee|The customer pays a flat return fee of R$ 19.90, which is deducted from the refund.]] No fee is charged when the item is wrong, incomplete or not as described. In those cases the seller covers the cost.
# 5. How to request a return
The customer opens the order page, selects the item and chooses a reason. The system creates a label within one hour. Labels expire after ten days. A customer who cannot print a label may show the code at any partner drop-off point.
# 6. Items that cannot be returned
- Personalised items made to the customer's order
- Perishable food and cut flowers
- Gift cards and digital codes
- Underwear and swimwear without the hygiene seal
# 7. Exceptions
A team lead may approve one exception per customer in any 12-month period. The reason must be written in the case notes. Repeated exceptions are reviewed every quarter by Customer Operations.
""",
)

DOCS["POL-RET-014_returns-policy_v2-2025"] = (
    "Returns Policy POL-RET-014, version 2 (2025)",
    """
# Status of this document
Policy ID: POL-RET-014. Version 2. [[ret_v2_effective|Effective from 1 February 2025.]] Owner: Customer Operations. This version replaces version 1. Orders placed before 1 February 2025 still follow version 1.
# 1. Purpose
This policy explains when a customer may send back an item bought on Quintal Market, who pays for the return, and how staff must handle the request. It applies to marketplace orders and to items sold directly by Quintal Market. Damaged items follow a separate policy, POL-DMG-009.
# 2. Return window
[[ret_v2_window|Customers may return an unopened item within 30 days of delivery.]] The window starts on the day after the carrier records the delivery. [[ret_v2_opened|Opened items may be returned within 10 days of delivery if they are clean and complete.]]
A request sent on the last day is accepted even if the parcel arrives at our warehouse later. Staff must not shorten the window for sale items.
# 3. Condition of the item
The item must be complete, with its manuals, cables and inner packaging. Staff at the returns desk check the serial number against the order. If parts are missing, the desk contacts the customer and waits three working days for an answer before the item is sent back.
---
# 4. Who pays for the return
[[ret_v2_fee|The first return of each calendar year is free; every later return costs the customer R$ 12.50.]] The fee is deducted from the refund. No fee is charged when the item is wrong, incomplete or not as described. In those cases the seller covers the cost.
# 5. How to request a return
The customer opens the order page, selects the item and chooses a reason. The system creates a label within one hour. [[ret_v2_label|Return labels expire after 15 days.]] A customer who cannot print a label may show the code at any partner drop-off point.
# 6. Items that cannot be returned
- Personalised items made to the customer's order
- Perishable food and cut flowers
- Gift cards and digital codes
- Underwear and swimwear without the hygiene seal
- [[ret_v2_mattress|Mattresses whose protective film has been removed]]
# 7. Exceptions
[[ret_v2_exception|A team lead may approve up to two exceptions per customer in any 12-month period.]] The reason must be written in the case notes. Repeated exceptions are reviewed every quarter by Customer Operations.
""",
)

DOCS["POL-REF-021_refund-policy"] = (
    "Refund Policy POL-REF-021",
    """
# 1. Scope
Policy ID: POL-REF-021. Effective from 1 February 2025. Owner: Finance Operations. This policy covers how and when money goes back to the customer. It does not decide whether a return is accepted; that is covered by POL-RET-014 and POL-DMG-009.
# 2. Refund timing
[[ref_card|Card refunds are sent to the card issuer within 5 working days after the returned item passes inspection.]] The issuer may need one or two more statements to show the credit. [[ref_pix|Pix refunds are paid within 24 hours after inspection.]] [[ref_boleto|Boleto payments are refunded by bank transfer within 7 working days, once the customer has given valid bank details.]]
Inspection itself must be finished within two working days of the parcel reaching the returns desk.
# 3. Refund amount
The refund includes the item price and any tax charged on it. [[ref_shipping|Original shipping is refunded only when the whole order is returned.]] When part of an order is returned, shipping stays with the carrier cost centre. Discounts are split across items in proportion to their price.
---
# 4. Approval limits
[[ref_limits|Support agents may approve refunds up to R$ 500; refunds from R$ 500.01 to R$ 3,000 need a team lead; anything above R$ 3,000 needs the Finance duty manager.]] Splitting one refund into smaller parts to stay under a limit is treated as misconduct.
| Role | Maximum refund | Second check |
| Support agent | R$ 500 | None |
| Team lead | R$ 3,000 | Random sample, 10% |
| Finance duty manager | No upper limit | Always, by Finance Controls |
# 5. Store credit
Customers may choose store credit instead of money. [[ref_credit|Store credit adds a 5% bonus and expires after 18 months.]] Staff must offer both choices and may not describe store credit as the only option.
# 6. Records
Every refund carries a reason code. The code list is kept in the support handbook. Finance reports refunds each month in the monthly review.
""",
)

DOCS["POL-DMG-009_damaged-goods-policy"] = (
    "Damaged Goods Policy POL-DMG-009",
    """
# 1. Scope
Policy ID: POL-DMG-009. Effective from 1 February 2025. Owner: Customer Operations. This policy covers items that arrive broken, crushed, wet or leaking. Ordinary returns follow POL-RET-014.
# 2. Reporting damage
[[dmg_window|Damage must be reported within 7 days of delivery.]] [[dmg_photos|The report needs three photos: the item, the inner packaging and the shipping label.]] A report without a label photo is put on hold, not rejected, and the customer is asked for the photo once.
Reports made after day 7 are closed without a refund unless an exception is approved. [[dmg_exception|An operations manager may accept a damage report up to 20 days after delivery when the customer was travelling or in hospital.]] A team lead cannot approve this exception.
# 3. What the customer receives
The customer chooses a replacement or a full refund, including shipping. If the item is out of stock, only a refund is offered. [[dmg_noreturn|Damaged items worth less than R$ 80 do not have to be sent back.]]
---
# 4. Who pays
| Cause of damage | Who pays | Evidence needed |
| Weak packaging by the seller | Seller | Photo of inner packaging |
| Carrier handling | Carrier | Photo of crushed outer box |
| Stored badly in our warehouse | Quintal Market | Warehouse inspection note |
| Cause unknown | [[dmg_unknown|Cost shared equally by seller and Quintal Market]] | Case notes |
# 5. Repeated damage
[[dmg_repeat|A seller with a damage rate above 2.5% in a calendar month must submit a packaging plan within 10 working days.]] The plan is checked by Seller Quality. If the rate stays above the limit for a second month, the product is hidden from search until the plan is approved.
# 6. Dangerous damage
Items with broken glass, leaking batteries or a smell of burning must not be shipped back. Staff mark the case HAZ and call the safety desk.
""",
)

DOCS["POL-SHP-007_shipping-policy_v1-2023"] = (
    "Shipping Policy POL-SHP-007, version 1 (2023)",
    """
# Status of this document
Policy ID: POL-SHP-007. Version 1. Effective from 10 April 2023. Owner: Logistics. [[shp_v1_status|This version was replaced by version 2 on 1 April 2025.]]
# 1. Shipping services
Quintal Market offers three services. The customer chooses one at checkout. Not every service is available for every address.
| Service | Delivery promise | Price rule |
| Economy | 8 to 12 working days | By weight and distance |
| Standard | 4 to 7 working days | By weight and distance |
| Express | 1 to 2 working days | Standard price plus R$ 24 |
# 2. Free shipping
[[shp_v1_free|Standard shipping is free for orders of R$ 199 or more.]] The limit is checked after discounts. Heavy items above 30 kg are never included.
# 3. Handling time
[[shp_v1_handling|Sellers must hand parcels to the carrier within 3 working days of payment approval.]] Pre-order items follow the date shown on the product page.
---
# 4. Lost parcels
[[shp_v1_lost|A parcel is treated as lost when there is no carrier scan for 15 days.]] Support opens a search with the carrier and tells the customer how long it will take. If the parcel is not found, the customer receives a replacement or a refund.
# 5. Addresses
Addresses are checked at checkout. A customer may change the address until the label is printed. After that, only the carrier can redirect the parcel, and a fee may apply.
# 6. Areas we do not serve
We do not deliver to post office boxes or military postal codes. Remote areas may need up to six more working days, and this is shown before payment.
""",
)

DOCS["POL-SHP-007_shipping-policy_v2-2025"] = (
    "Shipping Policy POL-SHP-007, version 2 (2025)",
    """
# Status of this document
Policy ID: POL-SHP-007. Version 2. [[shp_v2_effective|Effective from 1 April 2025.]] Owner: Logistics. This version replaces version 1 from April 2023.
# 1. Shipping services
Quintal Market offers three services. The customer chooses one at checkout. Not every service is available for every address.
| Service | Delivery promise | Price rule |
| Economy | 6 to 9 working days | By weight and distance |
| Standard | 3 to 5 working days | By weight and distance |
| Express | 1 working day | [[shp_v2_express|Standard price plus R$ 29]] |
# 2. Free shipping
[[shp_v2_free|Standard shipping is free for orders of R$ 249 or more.]] The limit is checked after discounts. [[shp_v2_heavy|Items above 25 kg are never included in free shipping.]]
# 3. Handling time
[[shp_v2_handling|Sellers must hand parcels to the carrier within 2 working days of payment approval.]] Pre-order items follow the date shown on the product page. Premium sellers have a shorter limit, set in their agreement.
---
# 4. Lost parcels
[[shp_v2_lost|A parcel is treated as lost when there is no carrier scan for 10 days.]] Support opens a search with the carrier and tells the customer how long it will take. If the parcel is not found, the customer receives a replacement or a refund.
# 5. Addresses
Addresses are checked at checkout. A customer may change the address until the label is printed. After that, only the carrier can redirect the parcel, and a fee may apply.
# 6. Areas we do not serve
We do not deliver to post office boxes or military postal codes. Remote areas may need up to four more working days, and this is shown before payment.
""",
)

DOCS["POL-DLV-011_delivery-performance-standard"] = (
    "Delivery Performance Standard POL-DLV-011",
    """
# 1. Why this standard exists
Policy ID: POL-DLV-011. Effective from 1 January 2025. Owner: Logistics. Teams used to count late orders in different ways. This standard gives one definition for every report and every seller review.
# 2. Definitions
[[dlv_late|An order is late when the customer receives it after the estimated delivery date shown at purchase.]] The comparison uses the full date and time. Only orders that were delivered are counted. Cancelled orders and orders still on the way are left out.
[[dlv_time|Delivery time is counted in calendar days from the purchase date to the date the customer receives the order.]]
[[dlv_lowreview|A low review is a review score of 1 or 2.]]
# 3. Targets
| Measure | Target | Reviewed |
| Share of late orders | [[dlv_target_late|At most 6% of delivered orders]] | Monthly |
| Average delivery time | [[dlv_target_time|At most 11 calendar days]] | Monthly |
| Share of low reviews | [[dlv_target_low|At most 12% of all reviews]] | Quarterly |
---
# 4. What happens when a target is missed
A miss in one month is discussed in the logistics meeting. A miss in two months in a row needs a written plan from the head of Logistics. [[dlv_escalate|A late share above 10% in any month is escalated to the operations director within 2 working days.]]
# 5. State level reviews
The same definitions are used for each customer state. A state is reviewed when it has at least 100 delivered orders in the period. Smaller states are reported but not judged, because a few orders can change the share a lot.
# 6. Data source
Reports use the order table of the data warehouse. Manual corrections are not allowed. If a carrier sends a wrong date, the carrier must correct it at the source.
""",
)

DOCS["POL-PRV-003_customer-data-privacy"] = (
    "Customer Data and Privacy Policy POL-PRV-003",
    """
# 1. Principles
Policy ID: POL-PRV-003. Effective from 15 January 2024. Owner: Legal. We collect only what we need to deliver an order, prevent fraud and meet tax rules. Staff see only the data their role needs.
# 2. Retention
| Data | Kept for | Then |
| Order and invoice records | [[prv_orders|10 years]] | Deleted |
| Support chat transcripts | [[prv_chat|24 months]] | Deleted |
| Call recordings | [[prv_calls|90 days]] | Deleted |
| Marketing consent | Until withdrawn | Kept as proof for 5 years |
# 3. Requests from customers
[[prv_request|A customer request to see or delete personal data must be answered within 15 calendar days.]] The privacy desk handles all requests. Support agents pass the request on the same day and do not promise a result.
Deletion does not cover invoice records that the law tells us to keep. The answer to the customer must say which records stay and why.
---
# 4. Sharing data
Sellers receive the customer's name, delivery address and order number. [[prv_phone|Sellers never receive the customer's phone number or email address.]] Carriers receive a masked phone number that stops working seven days after delivery.
# 5. Data incidents
[[prv_incident|Any suspected data incident must be reported to the privacy desk within 4 hours of discovery.]] The person who finds the problem reports it, even if they are not sure. Do not investigate alone and do not delete anything.
# 6. Training
All staff finish privacy training within their first 30 days and repeat it every year. Managers see the completion list each month.
""",
)

DOCS["POL-PAY-018_payment-methods"] = (
    "Payment Methods Policy POL-PAY-018",
    """
# 1. Accepted methods
Policy ID: POL-PAY-018. Effective from 1 June 2024. Owner: Finance Operations. Quintal Market accepts credit card, debit card, Pix, boleto and vouchers. Cash on delivery is not offered.
# 2. Instalments
[[pay_instalments|Credit card orders of R$ 120 or more may be paid in up to 10 instalments without interest.]] The smallest instalment is R$ 12. Debit card, Pix and boleto are always paid in full.
[[pay_long|A purchase with more than 6 instalments is called a long-instalment purchase and is reviewed by Finance every quarter.]]
# 3. Boleto
[[pay_boleto|A boleto expires 3 calendar days after it is issued.]] Stock is held until it expires. An expired boleto cannot be renewed; the customer places a new order.
# 4. Vouchers
Vouchers may be combined with one other method. [[pay_voucher|At most 2 vouchers can be used on one order.]] A voucher has no cash value and cannot be used to buy gift cards.
---
# 5. Fraud checks
[[pay_fraud|Orders above R$ 2,500 paid by credit card are checked by hand before payment is approved.]] The check takes up to one working day. The customer sees the status "Payment in review". Staff must not tell the customer which signal started the check.
# 6. Failed payments
The system tries a declined card once more after 30 minutes. After the second failure the customer is asked for another method. The basket is kept for 48 hours.
# 7. Chargebacks
Finance answers a chargeback within 7 working days, with the invoice, proof of delivery and the customer messages. Sellers must send their proof within 3 working days when asked.
""",
)

DOCS["POL-TRV-005_travel-and-expenses"] = (
    "Travel and Expenses Policy POL-TRV-005",
    """
# 1. Before you travel
Policy ID: POL-TRV-005. Effective from 1 March 2025. Owner: People Team. Book through the travel portal at least 10 days before departure. [[trv_approval|Trips that cost more than R$ 4,000 in total need approval from a director.]] Shorter notice is allowed for incidents and customer emergencies.
# 2. Daily limits
| Expense | Capital cities | Other cities |
| Hotel, per night | [[trv_hotel_capital|R$ 420]] | [[trv_hotel_other|R$ 310]] |
| Meals, per day | [[trv_meals_capital|R$ 130]] | [[trv_meals_other|R$ 95]] |
| Local transport, per day | R$ 80 | R$ 60 |
Alcohol is not paid back. Tips up to 10% are accepted when they appear on the receipt.
# 3. Flights and trains
Economy class is used for all flights. A flexible ticket is allowed only when the meeting date may still change. Trains may be booked in first class when the price is not higher than the flight.
---
# 4. Claiming expenses
[[trv_deadline|Claims must be sent within 20 calendar days after the trip ends.]] Every claim above R$ 30 needs a receipt. A photo of the receipt is enough. Late claims need a written reason and are paid only if the director agrees.
# 5. Using your own car
[[trv_km|Private car use is paid at R$ 1.15 per kilometre.]] Parking and tolls are paid separately with a receipt. Fines are never paid back.
# 6. Working with sellers
Meals with sellers are allowed when the names of all guests are on the claim. Gifts to sellers are limited to R$ 100 per person per year.
""",
)

DOCS["POL-WRK-002_remote-work"] = (
    "Remote Work Policy POL-WRK-002",
    """
# 1. Who can work remotely
Policy ID: POL-WRK-002. Effective from 1 July 2024. Owner: People Team. Office roles may work remotely after the first 60 days. Warehouse and returns desk roles work on site.
[[wrk_days|Office staff may work remotely up to 3 days per week.]] The team chooses its shared office days and writes them in the team calendar.
# 2. Equipment
[[wrk_budget|Each remote employee receives a one-time home office budget of R$ 1,800.]] The laptop, headset and security key come from IT and are not part of this budget. Equipment bought with the budget belongs to the employee after 12 months.
# 3. Working hours
[[wrk_core|Core hours are 10:00 to 15:00, São Paulo time.]] Outside core hours people choose their own schedule, as long as the legal rest time of 11 hours is respected.
---
# 4. Working from abroad
[[wrk_abroad|Working from another country is allowed for up to 20 working days per calendar year.]] The request goes to the People Team at least 30 days before. Some countries are excluded for tax or security reasons.
# 5. Security at home
Customer data may be opened only on company laptops. Screens must be locked when the employee leaves the desk. Printing customer data at home is not allowed. A lost device is reported to IT at once, at any hour.
# 6. Costs
The company pays R$ 90 per month towards internet costs. Electricity and rent are not covered.
""",
)

DOCS["INC-2025-0312_payment-gateway-outage"] = (
    "Incident Note INC-2025-0312: payment gateway outage",
    """
# Summary
Incident ID: INC-2025-0312. Date: 12 March 2025. Severity: 1. Incident lead: Renata Coelho.
[[inc312_duration|Card payments failed for 94 minutes, from 14:06 to 15:40.]] Pix and boleto kept working. [[inc312_orders|1,870 orders could not be completed during the outage.]] About 640 of these customers came back and paid within 24 hours.
# What happened
At 14:06 the payment provider refused every card request with the error code [[inc312_code|PGW-4031]]. The on-call engineer first suspected a provider outage, because the error came from the provider's side. At 14:50 the provider confirmed that its service was healthy and that our requests were signed with an old certificate.
# Root cause
[[inc312_cause|The client certificate for the payment gateway had expired.]] The renewal reminder was sent to a mailbox that nobody had read since a team change in November 2024. The certificate was not in the shared expiry calendar.
---
# Timeline
| Time | Event |
| 14:06 | First card payment refused |
| 14:11 | Alert reaches the on-call engineer |
| 14:50 | Provider confirms a certificate problem on our side |
| 15:32 | New certificate installed |
| 15:40 | Card payments back to normal |
# Actions
- Add every certificate to the shared expiry calendar. Owner: Platform. Done on 21 March 2025.
- [[inc312_alert|Alert 30 days and 7 days before any certificate expires.]] Owner: Platform. Done on 28 March 2025.
- Move renewal messages to the platform team channel. Owner: Platform. Done on 14 March 2025.
- Show a clear message at checkout that suggests Pix when cards fail. Owner: Checkout. Planned for the second quarter.
""",
)

DOCS["INC-2025-0419_warehouse-scanner-failure"] = (
    "Incident Note INC-2025-0419: warehouse scanner failure",
    """
# Summary
Incident ID: INC-2025-0419. Date: 19 April 2025. Severity: 2. Incident lead: Paulo Teixeira.
[[inc419_site|Handheld scanners stopped working at the Campinas warehouse (site code WH-CPQ2).]] The other warehouses were not affected. [[inc419_parcels|4,260 parcels left one day late.]]
# What happened
Scanners were updated during the night shift. At 05:30 the morning team could log in but could not confirm picks. Staff moved to paper lists at 06:15, which kept about one third of the normal speed. The scanners worked again at 13:20.
# Root cause
[[inc419_cause|Scanner firmware 7.2.1 could not read labels printed in the older Code 39 format.]] The test site had only new labels, so the test before the update did not find the problem.
---
# Actions
- [[inc419_fix|Return all scanners to firmware 7.1.8.]] Owner: Warehouse IT. Done on 19 April 2025.
- Test new firmware with both label formats before any rollout. Owner: Warehouse IT. Done on 6 May 2025.
- Update one zone first and wait 24 hours. Owner: Warehouse Operations. In use since 2 May 2025.
- Reprint old labels on slow-moving stock. Owner: Warehouse Operations. Planned for the third quarter.
# Customer contact
Customers with a late parcel received a message on the same day. Express customers had their express surcharge paid back automatically. No other compensation was offered. Support received 512 more contacts than on a normal Saturday.
""",
)

DOCS["INC-2025-0527_wrong-price-import"] = (
    "Incident Note INC-2025-0527: wrong price import",
    """
# Summary
Incident ID: INC-2025-0527. Date: 27 May 2025. Severity: 2. Incident lead: Marina Duarte.
[[inc527_products|318 kitchen products were shown at one tenth of their real price for 52 minutes.]] [[inc527_orders|Customers placed 903 orders at the wrong price.]]
# What happened
A seller uploaded a price file at 09:14. The file used a full stop for thousands and a comma for decimals. The import read the numbers the other way round. A price of 1.299,00 became 129.90. The error was seen by a category manager at 10:01, and the prices were corrected at 10:06.
# Decision on the orders
[[inc527_honour|Orders up to R$ 150 were honoured at the wrong price; larger orders were cancelled with a voucher of R$ 40.]] Legal agreed with this decision on the same day.
| Group | Orders | Result |
| Up to R$ 150 | 731 | Honoured |
| Above R$ 150 | 172 | Cancelled with voucher |
---
# Root cause
[[inc527_cause|The price import guessed the number format instead of asking the seller for it.]] There was no limit on how much a price could change in one import.
# Actions
- Ask for the number format in every price file. Owner: Seller Tools. Done on 9 June 2025.
- [[inc527_guard|Hold any import that changes a price by more than 40% until a person confirms it.]] Owner: Seller Tools. Done on 12 June 2025.
- Show the seller a preview with five example prices. Owner: Seller Tools. Planned for the third quarter.
""",
)

DOCS["AGR-STD_standard-seller-agreement"] = (
    "Standard Seller Agreement AGR-STD",
    """
# 1. Parties and start
Agreement type: AGR-STD, valid from 1 January 2025. This agreement is between Quintal Market and a seller on the standard plan. It starts when the seller accepts it in the seller portal.
# 2. Commission and fees
[[std_commission|The standard commission is 14% of the item price.]] Commission is not charged on shipping. [[std_monthly|There is no monthly fee on the standard plan.]] A listing is free for the first 500 products; each further group of 100 costs R$ 15 per month.
# 3. Payment to the seller
[[std_payout|Payouts are made 14 days after delivery is confirmed.]] Refunds are deducted from the next payout. If the balance is negative for more than 60 days, new listings are paused.
# 4. Handling time
The seller follows the handling time in the shipping policy POL-SHP-007. [[std_cancel|The seller may cancel at most 3% of orders in a calendar month.]]
---
# 5. Quality
The average review score is checked each month. [[std_review|A seller whose average review score is below 3.6 for two months in a row is put on a quality plan.]] A quality plan lasts 45 days and has weekly targets.
# 6. Ending the agreement
[[std_notice|Either side may end this agreement with 30 days' notice.]] Open orders must still be delivered. Quintal Market may end it at once for fraud, dangerous goods or false documents.
# 7. Product data
The seller owns the photos and texts and gives Quintal Market the right to use them while the product is listed. Wrong product data must be corrected within two working days after a message from Seller Quality.
""",
)

DOCS["AGR-PRM_premium-seller-agreement"] = (
    "Premium Seller Agreement AGR-PRM",
    """
# 1. Parties and start
Agreement type: AGR-PRM, valid from 1 January 2025. This agreement is between Quintal Market and a seller on the premium plan. It starts when both sides have signed it.
# 2. Commission and fees
[[prm_commission|The premium commission is 11% of the item price.]] Commission is not charged on shipping. [[prm_monthly|The premium plan costs R$ 349 per month.]] Listings are free without a limit on the number of products.
# 3. Payment to the seller
[[prm_payout|Payouts are made 5 days after delivery is confirmed.]] Refunds are deducted from the next payout. If the balance is negative for more than 60 days, new listings are paused.
# 4. Handling time
[[prm_handling|Premium sellers must hand parcels to the carrier within 1 working day of payment approval.]] [[prm_cancel|The seller may cancel at most 1.5% of orders in a calendar month.]]
---
# 5. Quality
The average review score is checked each month. [[prm_review|A premium seller whose average review score is below 4.1 for two months in a row moves back to the standard plan.]] The seller may apply again after 90 days.
# 6. Ending the agreement
[[prm_notice|Either side may end this agreement with 60 days' notice.]] Open orders must still be delivered. Quintal Market may end it at once for fraud, dangerous goods or false documents.
# 7. Extra services
Premium sellers have a named account manager and can test new tools early. [[prm_ads|The plan includes R$ 200 of advertising credit each month.]] Unused credit is lost at the end of the month.
""",
)

DOCS["AGR-HOM_home-goods-addendum"] = (
    "Home Goods Addendum AGR-HOM",
    """
# 1. When this addendum applies
Addendum type: AGR-HOM, valid from 1 April 2025. It adds rules for sellers of furniture, lighting and kitchen products. It is used together with the standard agreement AGR-STD or the premium agreement AGR-PRM. Where the texts differ, this addendum wins.
# 2. Commission
[[hom_commission|For furniture above R$ 1,000 the commission is reduced by 3 percentage points.]] The reduction applies to both plans and is worked out per item, not per order. Lighting and kitchen products keep the commission of the main agreement.
# 3. Packaging
[[hom_glass|Glass items must pass a drop test from 80 cm before they can be listed.]] The seller uploads a video of the test. Lamps must be packed in double-wall boxes with the bulb in its own sleeve.
---
# 4. Assembly
Furniture that needs assembly must have printed instructions in Portuguese and all tools except a screwdriver. [[hom_parts|Missing parts must be sent to the customer within 4 working days.]]
# 5. Spare parts and warranty
[[hom_warranty|Sellers of furniture give a warranty of 24 months; sellers of lighting give 12 months.]] The warranty covers material and production faults. It does not cover normal wear, wrong assembly or outdoor use of indoor products.
# 6. Large items
Items above 25 kg are delivered by two people. The customer chooses a four-hour window. A failed delivery caused by the customer costs R$ 60 for the second attempt.
""",
)

DOCS["GLO-001_company-glossary"] = (
    "Company Glossary GLO-001",
    """
# How to use this glossary
Document ID: GLO-001. Last review: May 2025. Owner: Data Team. Use these meanings in reports, dashboards and messages. If a team needs another meaning, it must give the measure another name.
# Money terms
- [[glo_gmv|GMV: the total value of items ordered, before discounts, refunds and cancellations. Shipping is not included.]]
- [[glo_net|Net revenue: commission plus seller fees plus sales of our own items, after refunds.]]
- [[glo_aov|AOV: average order value, which is GMV divided by the number of orders.]]
- [[glo_refund_rate|Refund rate: refunded value divided by GMV of the same month.]]
- Take rate: net revenue divided by GMV.
# Customer terms
- Active customer: a customer with at least one order in the last 12 months.
- [[glo_repeat|Repeat customer: a customer with two or more delivered orders in the last 180 days.]]
- NPS: share of promoters minus share of detractors, from the survey sent 10 days after delivery.
---
# Operations terms
- [[glo_otd|OTD: on-time delivery, the share of delivered orders that are not late under POL-DLV-011.]]
- [[glo_backlog|Backlog: paid orders that have not been handed to a carrier after 48 hours.]]
- First response time: minutes between a customer message and the first answer by a person. Automatic answers do not count.
- Dead stock: items in our warehouse with no sale in 180 days.
# Seller terms
- [[glo_gold|Gold badge: given to sellers with at least 200 orders in a quarter, a review average of 4.5 or more, and no open quality plan.]]
- Quality plan: a 45-day plan with weekly targets for a seller with low scores.
- SKU: one sellable product with its size and colour. Codes for lighting start with LUM and codes for kitchen start with KIT.
""",
)

DOCS["HBK-SUP_support-handbook"] = (
    "Customer Support Handbook HBK-SUP",
    """
# 1. How we answer
Document ID: HBK-SUP. Edition: March 2025. Owner: Customer Support. Say what will happen next, when it will happen and who will do it. Do not blame the seller or the carrier in front of the customer.
# 2. Response targets
| Channel | First answer | Solved within |
| Chat | [[hbk_chat|2 minutes]] | Same conversation |
| Phone | [[hbk_phone|45 seconds]] | Same call |
| Email | [[hbk_email|8 working hours]] | 3 working days |
| Social media | 1 hour | 2 working days |
# 3. Priority levels
P1 is danger to a person or a data incident. P2 is a customer without money or goods. P3 is everything else. [[hbk_p1|P1 cases must be passed to the duty manager within 15 minutes.]]
---
# 4. Refund reason codes
| Code | Meaning | Who pays by default |
| R10 | Changed mind | Customer pays return fee |
| R20 | Not as described | Seller |
| [[hbk_r35|R35]] | Arrived damaged | See POL-DMG-009 |
| R40 | Never arrived | Carrier |
| R55 | Wrong price or duplicate payment | Quintal Market |
Use one code per refund. If two codes fit, use the one with the higher number.
# 5. Goodwill vouchers
[[hbk_voucher|An agent may give one goodwill voucher of up to R$ 30 per order; a team lead may give up to R$ 120.]] Vouchers are for our mistakes, not for angry messages. Write the reason in the case notes.
---
# 6. Difficult conversations
Stay calm, repeat the problem in your own words and offer the next step. If a customer makes threats, end the conversation and tell your team lead. [[hbk_break|After a threatening call the agent takes a 15-minute break, which counts as working time.]]
# 7. Opening hours
[[hbk_hours|Phone support is open from 08:00 to 20:00 on weekdays and from 09:00 to 15:00 on Saturdays.]] Chat is open every day from 07:00 to 23:00. On public holidays only chat is open.
# 8. Languages
Support is offered in Portuguese and Spanish. English messages are answered by email only.
""",
)

DOCS["CAT-LUM_lighting-product-codes"] = (
    "Lighting Product Codes CAT-LUM",
    """
# 1. About this list
Document ID: CAT-LUM. Edition: June 2025. Owner: Category Team Home. Codes start with LUM. The last letter shows the colour: B is black, W is white, C is copper. Never reuse the code of a product that is no longer sold.
# 2. Table and floor lamps
| Code | Name | Price | Weight | Supplier |
| LUM-2204-B | Aroeira table lamp | R$ 189 | 1.9 kg | Luz do Vale |
| LUM-2204-W | Aroeira table lamp | R$ 179 | 1.9 kg | Luz do Vale |
| [[lum_2240|LUM-2240-C | Ipê floor lamp | R$ 459 | 6.4 kg | Fábrica Sol Nascente]] |
| LUM-2242-B | Jacarandá floor lamp | R$ 529 | 7.1 kg | Fábrica Sol Nascente |
| LUM-2261-W | Cedro reading lamp | R$ 139 | 1.1 kg | Luz do Vale |
---
# 3. Ceiling lamps
| Code | Name | Price | Weight | Supplier |
| LUM-3310-B | Angico pendant | R$ 249 | 2.3 kg | Oficina Clara |
| [[lum_3301|LUM-3301-B | Angico pendant, large | R$ 389 | 3.8 kg | Oficina Clara]] |
| LUM-3345-C | Sucupira chandelier | R$ 1,290 | 11.5 kg | Fábrica Sol Nascente |
| LUM-3350-W | Peroba ceiling light | R$ 219 | 1.7 kg | Luz do Vale |
# 4. Product notes
[[lum_recall|Code LUM-2261-W is under recall since 4 June 2025 because the switch can overheat.]] Do not sell it and do not ship replacements. Customers receive a full refund without sending the lamp back.
The Sucupira chandelier is always delivered by two people. The Angico pendants use the same ceiling plate, so one spare part fits both sizes.
""",
)

DOCS["CAT-KIT_kitchen-product-codes"] = (
    "Kitchen Product Codes CAT-KIT",
    """
# 1. About this list
Document ID: CAT-KIT. Edition: June 2025. Owner: Category Team Home. Codes start with KIT. The last two digits show the size in litres or centimetres. Never reuse the code of a product that is no longer sold.
# 2. Pans and pots
| Code | Name | Price | Stock site | Supplier |
| KIT-5120-24 | Serra frying pan 24 cm | R$ 119 | WH-CPQ2 | Metalúrgica Pinhal |
| KIT-5120-28 | Serra frying pan 28 cm | R$ 149 | WH-CPQ2 | Metalúrgica Pinhal |
| [[kit_5201|KIT-5201-05 | Barro stock pot 5 l | R$ 210 | WH-REC1 | Olaria Boa Terra]] |
| KIT-5210-05 | Barro casserole 5 l | R$ 265 | WH-REC1 | Olaria Boa Terra |
---
# 3. Small machines
| Code | Name | Price | Stock site | Supplier |
| [[kit_6402|KIT-6402-02 | Manhã coffee maker 2 l | R$ 329 | WH-CWB3 | Elétrica Araucária]] |
| KIT-6420-02 | Manhã kettle 2 l | R$ 189 | WH-CWB3 | Elétrica Araucária |
| KIT-6455-01 | Pilão spice grinder 1 l | R$ 159 | WH-CWB3 | Elétrica Araucária |
# 4. Product notes
[[kit_voltage|The Manhã coffee maker is sold only in 220 V.]] The product page must say this next to the price. The Barro pots cannot be used on induction. Serra pans have a care leaflet in the box; agents can send it by email.
""",
)

DOCS["OPS-WHS_warehouse-directory"] = (
    "Warehouse Directory OPS-WHS",
    """
# 1. Sites
Document ID: OPS-WHS. Edition: May 2025. Owner: Warehouse Operations.
| Site code | City | Floor area | Daily capacity | Site manager |
| WH-CPQ2 | Campinas | 18,400 m2 | [[whs_cpq|21,000 parcels]] | [[whs_mgr_cpq|Helena Prado]] |
| WH-REC1 | Recife | 9,600 m2 | 8,500 parcels | [[whs_mgr_rec|Davi Nogueira]] |
| WH-CWB3 | Curitiba | 12,100 m2 | 13,200 parcels | [[whs_mgr_cwb|Sofia Lemos]] |
# 2. Cut-off times
[[whs_cutoff|Orders paid before 13:00 leave the warehouse on the same working day.]] Express orders have a later limit of 15:30. In November the limit for normal orders moves to 11:00.
# 3. Returns desk
[[whs_returns|All returned parcels are inspected in Curitiba (WH-CWB3).]] The other sites do not inspect returns. A return that arrives at the wrong site is sent on within one working day.
---
# 4. Safety
[[whs_drill|Each site holds an evacuation drill every 4 months.]] Forklift drivers renew their licence every two years. Visitors wear a yellow vest and stay with their host.
# 5. Stock counts
Fast-moving items are counted every week, other items every quarter. [[whs_diff|A stock difference above 0.8% of the counted value is reported to Finance.]] The site manager signs each count.
# 6. Peak season
From 10 November to 23 December each site adds a night shift. Holiday requests for this period must be sent before 31 August. Temporary staff receive two days of training before they work alone.
""",
)

# Facts that are deliberately absent. Questions about them must be refused.
MISSING = [
    "The name of the chief executive or any director",
    "Office address or number of employees",
    "Parental leave, salaries or bonuses",
    "Monthly results for July 2025 or later, or before January 2025",
    "Delivery to other countries and customs duties",
    "The commission of any competitor",
    "Marketing spend",
]
