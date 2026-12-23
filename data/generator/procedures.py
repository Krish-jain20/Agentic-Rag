"""A dense third page for each hand-written document: worked cases and step-by-step procedures.

These pages are longer than one chunk on purpose, and they mention topics of other documents,
so the search has to tell similar passages apart.
"""

PROCEDURES: dict[str, str] = {
    "POL-RET-014_returns-policy_v1-2023": """
# 8. Worked cases
Case A. A customer receives a blender on 3 May and asks to return it unopened on 16 May. The request is inside the window, so the desk creates a label. The return fee is taken from the refund because the customer changed their mind.
Case B. A customer opens a box and finds a blue lamp instead of a white one. The item does not match its description, so the opened box is accepted. The seller covers the return cost and no fee is charged. The agent attaches the customer's photo to the case.
Case C. A customer returns a set of four chairs but keeps one. The set is sold as one product, so a partial return is not possible. The agent offers to send the whole set back or to keep all four chairs.
# 9. Steps for the returns desk
Scan the label first. If the label cannot be read, search by order number and print a new one. Compare the item with the photos on the product page. Check the serial number, then the accessories, then the inner packaging. Write down any difference before the parcel is moved, because later notes are hard to defend when a seller disagrees.
Place the item in one of three zones. Zone 1 is for items that can be sold again as new. Zone 2 is for items that need new packaging. Zone 3 is for items that go back to the seller. Items must not stay in a zone for more than five working days. The shift lead checks the zones every evening and signs the list.
# 10. Talking to the customer
Tell the customer the refund amount before they send the parcel, including the return fee when it applies. Explain that the time of the refund depends on the payment method. Do not promise a date. If the customer asks why an item cannot be returned, name the rule and send a link to this policy. Do not call an item "used" unless the desk has checked it.
If the seller and the customer disagree about the condition of the item, the case goes to a team lead. The team lead looks at the photos from the desk and decides within two working days. The decision is final for the seller. The customer may ask for one review by Customer Operations.
""",
    "POL-RET-014_returns-policy_v2-2025": """
# 8. Worked cases
Case A. A customer receives a kettle on 2 March and asks to return it unopened on 30 March. The request is inside the window, so the desk creates a label. It is the customer's first return this year, so no fee is taken.
Case B. A customer opens a coffee maker, uses it twice and asks to return it six days after delivery. The item is clean and complete, so the opened item is accepted. If the desk finds coffee inside the machine, it is not clean, and the item goes back to the customer.
Case C. A customer returns a floor lamp in April and a set of towels in August. The April return was free. The August return is the second in the same calendar year, so the fee is taken from the refund.
Case D. A customer placed an order on 30 January 2025 and received it on 6 February 2025. The order date decides which version applies, so version 1 is used, even though the parcel arrived after the change.
# 9. Steps for the returns desk
Scan the label first. If the label cannot be read, search by order number and print a new one. Compare the item with the photos on the product page. Check the serial number, then the accessories, then the inner packaging. Take a photo of every item worth more than R$ 300 before it is moved.
Place the item in one of three zones. Zone 1 is for items that can be sold again as new. Zone 2 is for items that need new packaging. Zone 3 is for items that go back to the seller. Items must not stay in a zone for more than three working days. The shift lead checks the zones every evening and signs the list.
# 10. Talking to the customer
Tell the customer the refund amount before they send the parcel. Look up how many returns they have made in the calendar year, so that the fee is not a surprise. Explain that the time of the refund depends on the payment method. If the seller and the customer disagree about the condition of the item, the case goes to a team lead, who decides within two working days.
""",
    "POL-REF-021_refund-policy": """
# 7. Worked cases
Case A. A customer returns one of two items. The order had a discount of R$ 40 on R$ 400. The returned item cost R$ 100, so its share of the discount is R$ 10, and the refund for the item is R$ 90. Shipping is not refunded, because the other item was kept.
Case B. A customer paid half with a voucher and half by card. The card part goes back to the card. The voucher part comes back as a new voucher with the same end date as the old one.
Case C. A customer paid in instalments. The whole amount is returned to the issuer, and the issuer decides how the credit appears on the statement. Agents should explain this before the customer chooses between money and store credit.
# 8. Steps for a refund
Open the order and check that the return or damage case has the status "Accepted". Choose the reason code. Check the amount that the system suggests and compare it with the item price, the discount share and the return fee. If you change the amount, write why. Send the refund for approval when it is above your limit. Do not ask a colleague to approve a refund for a customer you know personally.
When the bank refuses a refund, the system tries again on the next working day. After two failures the case goes to Finance Operations, who contact the customer for new details. Bank details may be sent only through the secure form, never by chat, phone or email.
# 9. Checks by Finance
Every week Finance Controls takes a sample of approved refunds. They look for wrong reason codes, amounts that do not match the item, and several refunds to the same bank account. A wrong code is corrected and the agent is told. Suspected fraud is reported to the head of Finance Operations on the same day and is not discussed in the team channel.
Refunds for orders older than 180 days are always checked by a person, because the original card may no longer exist. The customer is told that this can add three working days.
""",
    "POL-DMG-009_damaged-goods-policy": """
# 7. Worked cases
Case A. A lamp arrives with a broken shade on a Monday. The customer sends two photos on Wednesday but forgets the shipping label. The report is on hold. The agent asks once for the label photo. When it arrives, the case continues with the date of the first report.
Case B. A pan arrives with a small scratch. The customer wants to keep it for a lower price. This policy does not include price reductions. The agent offers a replacement or a refund and does not make a private deal.
Case C. A box of glasses arrives wet. The outer box is crushed and the carrier's photo shows the damage. The carrier pays. The claim to the carrier must be sent within five working days, with the photo and the delivery record.
Case D. A chair arrives broken and there is no photo of the inner packaging because it was thrown away. The cause stays unknown. The case notes must say what was asked and what the customer answered.
# 8. Steps for the agent
Say sorry once and ask for the photos. Check the delivery date in the carrier record, not the date the customer remembers. Open a damage case and choose the likely cause. Offer the two choices, replacement or refund, in the same message. If the product is heavy, check whether a pick-up at the customer's home is possible before you create a label.
Tell the customer to keep the packaging until the case is closed. The carrier may send a person to look at it. If the customer has already thrown it away, note this in the case and continue; it is not a reason to refuse.
# 9. Steps for Seller Quality
Look at the damage list every Monday. Group the cases by seller and by product. A product with three damage cases in one week gets a test order, which is opened in front of a camera. Send the video to the seller with clear advice, such as a stronger box or more filling. Follow the next twenty orders of that product. Close the topic only when none of them arrives damaged.
""",
    "POL-SHP-007_shipping-policy_v1-2023": """
# 7. Worked cases
Case A. A basket costs R$ 215 and has a voucher of R$ 20. The value after the discount is R$ 195, so the order is under the limit and the customer pays for shipping.
Case B. A customer orders a wardrobe of 42 kg and a lamp. The wardrobe is a heavy item and is charged by weight. The lamp is checked on its own against the limit for free shipping.
Case C. The tracking page shows no movement for a week. The parcel is late, but it is not yet lost. The agent checks the last scan, tells the customer the date on which a search can start, and sets a reminder.
# 8. Steps for a carrier search
Open the search form and enter the tracking number, the weight and a photo of a similar box. The carrier answers within three working days. If the parcel is found, the carrier gives a new delivery date. If it is not found, the agent offers a replacement or a refund and closes the case with the code for a parcel that never arrived.
Do not start a second search for the same parcel. If the parcel turns up after a refund, the customer may keep it and pay again, or refuse it at the door.
# 9. Packing rules for our own warehouses
Choose the smallest box that leaves three centimetres of space on every side. Fill the space with paper. Do not use old boxes with another carrier's label. Put the packing list on top of the items. Seal the box with two strips of tape, one along the opening and one across it. Fragile items need a sticker on two sides.
Boxes above 20 kg need a second person or a lifting table. The label goes on the largest side and must lie flat. A label that goes over an edge often cannot be read, and the parcel is then sorted by hand, which costs about one day.
# 10. Delivery attempts
The carrier tries three times on different working days. After the third attempt the parcel waits at the nearest partner point for seven days. Then it returns to us and the order is refunded without the shipping cost.
""",
    "POL-SHP-007_shipping-policy_v2-2025": """
# 7. Worked cases
Case A. A basket costs R$ 260 and has a voucher of R$ 20. The value after the discount is R$ 240, so the order is under the limit and the customer pays for shipping.
Case B. A customer orders a bookcase of 28 kg and a lamp. The bookcase is a heavy item and is charged by weight. The lamp is checked on its own against the limit for free shipping.
Case C. The tracking page shows no movement for a week. The parcel is late, but it is not yet lost. The agent checks the last scan, tells the customer the date on which a search can start, and sets a reminder.
# 8. Steps for a carrier search
Open the search form and enter the tracking number, the weight and a photo of a similar box. The carrier answers within two working days. If the parcel is found, the carrier gives a new delivery date. If it is not found, the agent offers a replacement or a refund and closes the case with the code for a parcel that never arrived.
Do not start a second search for the same parcel. If the parcel turns up after a refund, the customer may keep it and pay again, or refuse it at the door.
# 9. Packing rules for our own warehouses
Choose the smallest box that leaves three centimetres of space on every side. Fill the space with paper; plastic filling is no longer used. Put the packing list on top of the items. Seal the box with two strips of tape, one along the opening and one across it. Fragile items need a sticker on two sides.
Boxes above 20 kg need a second person or a lifting table. The label goes on the largest side and must lie flat. A label that goes over an edge often cannot be read, and the parcel is then sorted by hand, which costs about one day.
# 10. Delivery attempts
The carrier tries twice on different working days. After the second attempt the parcel waits at the nearest partner point for ten days. Then it returns to us and the order is refunded without the shipping cost. Customers can choose a partner point at checkout, and then no home delivery is tried.
""",
    "POL-DLV-011_delivery-performance-standard": """
# 7. Worked cases
Case A. The estimated date is 14 May and the customer receives the parcel on 15 May at 09:00. The order is late, even if the carrier was only a few hours behind.
Case B. The estimated date is 14 May and the customer asks for delivery on 20 May because of a holiday. The estimated date shown at purchase does not change, so the order still counts as late. The logistics report may mention the reason in a comment, but the number stays.
Case C. The order was cancelled on the way. It is not a delivered order and does not appear in the share at all.
Case D. The parcel was delivered to a neighbour. The time of that delivery counts, because the customer could collect it from then on.
# 8. How to work out the monthly share
Take all orders that were delivered and have a customer delivery time. Count those that arrived after the estimated date. Divide the second number by the first. Show the result with one decimal place and always show both counts next to it. A share without its counts must not be used in a presentation.
The month of an order is the month of purchase, not the month of delivery. This means that the number for the last month can still change for some weeks. The report marks such months as preliminary until 45 days have passed.
# 9. Common mistakes
Teams have mixed up the date when the parcel was given to the carrier and the date when the customer received it. Only the second one matters here. Teams have also counted open orders as on time, which makes the share look better than it is. A third mistake is to use working days for the delivery time; this standard uses calendar days, because customers do not stop waiting at the weekend.
# 10. Who does what
The Data Team keeps the query and changes it only with a written request. Logistics explains the result. Seller Quality uses the same numbers for talks with sellers, but looks at the handling time separately, because a late order can be the fault of the seller, the carrier or the warehouse.
""",
    "POL-PRV-003_customer-data-privacy": """
# 7. Worked cases
Case A. A customer writes in the chat: "Delete everything you have about me." The agent thanks the customer, passes the request to the privacy desk on the same day and says that the desk will answer. The agent does not delete anything.
Case B. A seller asks for a customer's phone number to agree on a delivery time. The agent refuses and offers to pass on a message. The seller may use the message tool on the order page, which hides contact details on both sides.
Case C. An agent sends an email with an order list to the wrong seller. This is a suspected data incident, even if the seller promises to delete the email. The agent reports it at once and writes down the time, the address and the content of the list.
Case D. A police officer calls and asks for an address. Nobody gives personal data on the phone. The caller is asked to send a written request to the legal team.
# 8. Steps for the privacy desk
Confirm who the person is. Use the email address of the account and one detail of a past order. Never ask for a photo of an identity card unless the legal team agrees. Collect the data from the order system, the support tool and the marketing tool. Check that the file does not contain data of other people, for example a neighbour's name in a delivery note.
Send the file through the secure download page. The link works for seven days. Write the date of the request, the date of the answer and the name of the person who checked it in the register. The register is reviewed every quarter.
# 9. Working with suppliers
A supplier that handles personal data needs a signed data agreement before the first record is sent. The agreement names the purpose, the storage place and the date of deletion. Test systems use invented data only. A supplier that wants to use another company for part of the work must ask us first. When a contract ends, the supplier confirms the deletion in writing within thirty days.
""",
    "POL-PAY-018_payment-methods": """
# 8. Worked cases
Case A. A basket costs R$ 119 and the customer asks for instalments. The order is just under the limit, so the card is charged in full. The agent may tell the customer about the limit but may not suggest buying more.
Case B. A customer has three vouchers of R$ 20. Two can be used on this order. The third stays valid for a later order until its end date.
Case C. A customer pays a boleto one day after it has expired. The bank usually refuses the payment. If the bank accepts it, Finance returns the money, because the stock may already be sold. The customer then places a new order.
Case D. A customer pays with Pix but closes the page too early. The payment normally arrives within a minute. If the order is still open after thirty minutes, the agent asks for the Pix receipt and sends it to Finance.
# 9. Steps for payments in review
The payment team looks at the delivery address, the age of the account and earlier orders. They may call the customer on the number in the account. They never ask for the full card number or the security code. When the review is finished, the order is approved or cancelled. A cancelled order gives the money back at once, and the customer receives a short message without details about the check.
A customer who fails the review twice is blocked from card payments for ninety days and can still use Pix. The team lead may lift the block when the customer proves that the card is their own.
# 10. Notes for reports
Reports show the payment method of the largest part when an order has two methods. The number of instalments is taken from the card payment. Vouchers are shown on their own line. Values are shown in reais and never converted. When a report compares two periods, it must say whether chargebacks have already been taken out, because they arrive up to ninety days after the order.
""",
    "POL-TRV-005_travel-and-expenses": """
# 7. Worked cases
Case A. An employee stays two nights in Recife, a capital city, for R$ 400 per night. This is inside the hotel limit. Dinner costs R$ 90 and lunch R$ 50 on the same day, so R$ 10 of the meals are not paid back.
Case B. An employee visits a seller in Campinas, which is not a capital city, and finds only a hotel for R$ 350. The travel desk confirms in writing that no cheaper room was free. The higher price is then paid in full.
Case C. A trip was planned for R$ 3,900 and ends up at R$ 4,300 because of a changed flight. The director approves the extra cost after the trip, with the reason on the claim.
Case D. An employee adds two private days to a work trip. The company pays the travel cost that the work trip alone would have had. The private nights and meals are not part of the claim.
# 8. Steps for a claim
Open the expense tool and create one claim per trip. Add each receipt with its date and type. Choose the city, so that the tool can compare the amount with the daily limit. Write one sentence for every amount above the limit. Send the claim to your manager, who checks the purpose of the trip. Finance then checks the receipts and pays with the next salary run.
Receipts in another language need a short translation of the main words. A card statement is not a receipt, because it does not show what was bought. When a receipt is lost, write a note with the place, the date and the amount. This is accepted twice per year.
# 9. Staying safe
Send your travel plan to your manager. Do not work on customer data in trains or cafés where others can see the screen. If a trip becomes unsafe because of weather or strikes, change the booking first and ask for approval later. The travel desk can be reached at any hour during a trip. Employees who drive must stop after two hours for at least fifteen minutes.
""",
    "POL-WRK-002_remote-work": """
# 7. Worked cases
Case A. An employee in Finance wants to work from home on Monday, Tuesday and Friday. This is inside the weekly limit. The team has chosen Wednesday as its shared office day, so the plan fits.
Case B. A new employee asks to work from home in the second week. The first 60 days are spent mostly in the office, because it is easier to learn from colleagues there. The manager may allow single days for a doctor's visit or a delivery.
Case C. An employee buys a chair for R$ 900 and a desk for R$ 1,100. The total is more than the home office budget. The company pays up to the budget and the employee pays the rest.
Case D. An employee wants to work from Portugal for five weeks. This is 25 working days, which is more than the yearly limit. The employee can shorten the stay or take holiday for the remaining days.
# 8. Steps for managers
Talk about the plan with each person once per quarter. Look at results, not at the hours someone is online. Write down shared office days in the team calendar at least two weeks before. When a person asks for a different rhythm because of family or health, look for a solution with the People Team first and answer within ten working days.
A manager may ask a person to come to the office for training, an audit or a serious incident. One day of notice is enough. This does not change the number of remote days in the following week.
# 9. Meetings
Meetings with people in different places are held online for everyone, so that all have the same chance to speak. Start five minutes after the hour to give people a short break. Send documents one day before. Decisions are written in the channel of the team. Recordings are made only when all people agree and are deleted after thirty days.
# 10. Health
Take a break from the screen every hour. The company offers a video call with an expert who checks the chair, the table and the height of the screen. Accidents at home during working time are reported to the People Team on the same day.
""",
    "INC-2025-0312_payment-gateway-outage": """
# How customers were affected
Customers saw a short message that the card was refused. Many tried a second card, which also failed. The support team received the first chat at 14:09. By 15:00 the waiting time in chat was above ten minutes. Agents were told to suggest Pix, but the first message with this advice was sent only at 14:35, because nobody was sure whether Pix was safe to use.
Some customers were afraid that they had paid twice. The payment team checked all card requests from the afternoon. No card was charged, because the provider refused the requests before any money moved. A message with this information was sent to all affected customers on the next morning.
# What went well
The alert worked and reached the right person within five minutes. The status page was updated every twenty minutes. The provider answered the phone quickly and shared its own log. The new certificate could be installed without stopping the shop, so other payment methods were never interrupted.
# What did not go well
We lost time because we looked for the fault at the provider first. The error text said that the request was not trusted, which points to a certificate, but the runbook did not explain this code. The person who had renewed the certificate last year had moved to another team. The access rights for the certificate store had to be requested during the incident, which took eleven minutes.
# Questions for the review
Why did one person's mailbox hold the only reminder? How many other certificates have the same problem? The review found four more certificates that would expire within six months. All of them are now in the shared calendar. The runbook has a new page with the most common gateway codes and their meaning.
# Lessons
Look at our own side and the provider's side at the same time, with two people. Write down who owns every technical account, and check the list when a team changes. Test the renewal once per year, even when the certificate is still valid for a long time.
""",
    "INC-2025-0419_warehouse-scanner-failure": """
# How the team worked during the failure
The shift lead divided the hall into four areas and gave each area a printed list. Two people worked together: one read the shelf number and the other ticked the line. Finished lists were typed into the system by the office team. This was slow, but only nineteen parcels were packed with a wrong item, which is close to a normal Saturday.
Parcels for express customers were picked first. The carrier agreed to send the last truck two hours later. Standard parcels that were not ready waited for the next truck, which was after the weekend for some routes.
# What went well
The team knew the paper process because it had been practised in February. The older firmware file was still on the local server. The site manager decided quickly to stop the search for a clever fix and to go back to the old version. The other warehouses had not started the update, so they could take over some orders for kitchen products.
# What did not go well
All devices were updated in the same night. The release note of the supplier did mention a change in the reading of labels, but the note was in a long file and nobody had marked it. The people who do the updates were at home when the morning team started, and the phone list was out of date.
# Questions for the review
Why was there no old label at the test site? The test site gets its boxes from new deliveries, while the old labels are on stock that has been in the hall for more than a year. The test plan now has a box with ten labels of every type that is still in use.
# Lessons
Update a small group first and wait. Ask the supplier for a short list of changes that may affect reading, printing and login. Keep the old version ready for at least thirty days. Practise the paper process twice per year and invite the office team, because typing the lists took longer than the picking itself.
""",
    "INC-2025-0527_wrong-price-import": """
# How the wrong prices were found
A category manager looked at the list of top products and saw a set of pans that is normally in place ninety. Its price was R$ 34.90 instead of R$ 349.00. She checked two more products of the same seller and called the seller tools team. At the same time a customer asked in the chat whether the price was real. The agent had also opened a ticket, but with normal priority.
# How the prices were corrected
The team first hid all products of the seller, which took four minutes. Then they restored the prices from the copy that is made every night. The products were shown again after a check of twenty random items. The search page showed some old prices for a few minutes longer, because its copy is refreshed only every five minutes.
# How customers were told
Customers whose order was cancelled received a message on the same afternoon. It explained the mistake in two sentences and named the voucher. Support prepared one answer for all channels. About sixty customers complained, and nine asked for the item at the wrong price. Legal answered those nine letters.
# What went well
The nightly copy was complete. The rule for small orders was decided within two hours, so agents could give a clear answer. The seller was open about the mistake and helped to check the file.
# What did not go well
The import tool showed a green message although hundreds of prices had changed at once. The tool did not show the old price next to the new one. The ticket from the chat agent waited for twenty minutes, because price errors were not on the list of urgent topics.
# Lessons
Never guess what a number means; ask. A large change needs a second look by a person, even if this is less comfortable for sellers. Price errors are now treated as priority P2 in support. The seller tools team will also test files with other formats, such as prices with a currency sign or with spaces between thousands.
""",
    "AGR-STD_standard-seller-agreement": """
# 8. Worked cases
Case A. A seller sells a pot for R$ 200 and the customer pays R$ 25 for shipping. The commission is worked out on R$ 200 only. The shipping amount is passed to the carrier.
Case B. A seller has 640 products. The first 500 are free. The other 140 fall into two groups of up to 100, so the seller pays for two groups in that month.
Case C. A seller cancels 9 of 250 orders in a month, which is above the limit. The first time, the seller gets a message and a short call. The second time within six months, the products are shown lower in the search results for thirty days.
Case D. A seller wants to change to the premium plan. The change starts on the first day of the next month. Orders placed before that day keep the commission of the standard plan.
# 9. Seller duties
The seller checks the stock at least once per day and corrects it in the portal. The seller answers customer questions within one working day. Invoices are sent with every parcel. Products that need a safety mark are listed only with the certificate. The seller tells Quintal Market about a recall on the same day and stops the sale at once.
The seller may not put advertising for other shops into the parcel and may not ask the customer to order outside the marketplace. Reviews may not be bought or exchanged for gifts. A breach of these rules leads to a written warning. The third warning within a year ends the agreement.
# 10. Disagreements
When a seller does not agree with a decision about a return or a damage case, the seller opens a dispute in the portal within ten working days and adds photos or documents. A person who was not part of the first decision looks at the case and answers within five working days. During this time the amount is held back and is not paid to either side.
If both sides still disagree, they try to find a solution in a call with a mediator. The cost of the mediator is shared. Only after this step can a court be asked. The law of Brazil applies.
""",
    "AGR-PRM_premium-seller-agreement": """
# 8. Worked cases
Case A. A seller sells a pot for R$ 200 and the customer pays R$ 25 for shipping. The commission is worked out on R$ 200 only. The shipping amount is passed to the carrier.
Case B. A seller has 2,300 products. There is no extra listing cost on this plan. The seller pays only the monthly fee and the commission.
Case C. A seller cancels 5 of 250 orders in a month. This is above the limit of this plan, although it would be allowed on the standard plan. The account manager calls the seller in the same week and agrees on steps.
Case D. A seller falls back to the standard plan. The change starts on the first day of the next month. The monthly fee for the running month is not paid back, and unused advertising credit is lost.
# 9. Seller duties
The seller checks the stock at least twice per day and connects the stock system through the interface when more than 1,000 products are listed. The seller answers customer questions within four working hours. Invoices are sent with every parcel. The seller tells Quintal Market about a recall on the same day and stops the sale at once.
The seller may not put advertising for other shops into the parcel and may not ask the customer to order outside the marketplace. Reviews may not be bought or exchanged for gifts. A breach of these rules leads to a written warning. The second warning within a year ends the premium plan.
# 10. Working with the account manager
The account manager and the seller meet once per month. They look at sales, cancellations, reviews and stock. Before large campaigns the seller sends a stock plan at least three weeks ahead. The account manager can reserve space on the category page, but cannot promise a number of orders.
# 11. Disagreements
The seller opens a dispute in the portal within ten working days and adds photos or documents. A person who was not part of the first decision answers within three working days. During this time the amount is held back and is not paid to either side. If both sides still disagree, they try to find a solution in a call with a mediator. The law of Brazil applies.
""",
    "AGR-HOM_home-goods-addendum": """
# 7. Worked cases
Case A. A standard seller sells a sofa for R$ 2,400 and a side table for R$ 380 in one order. The reduction applies to the sofa, because its price is above the limit. The side table keeps the normal commission of the main agreement.
Case B. A seller lists a glass vase without a test video. The listing stays hidden. When the video shows a broken vase, the seller changes the packaging and sends a new video. There is no limit on the number of attempts.
Case C. A customer finds that two screws are missing from a shelf. The seller sends the screws by letter within the time for missing parts. The customer does not have to return the shelf. If the parts do not arrive in time, the customer may choose a refund.
Case D. A lamp stops working after ten months. The fault is inside the warranty for lighting. The seller repairs the lamp, replaces it or pays the money back. The customer chooses when a repair would take longer than 30 days.
# 8. Product pages for home goods
Every page shows the size of the product and the size of the packed parcel. Furniture pages show the weight, the largest load and the number of people needed for assembly. Lighting pages show the type of bulb, the voltage and whether a bulb is included. Kitchen pages show whether a product can be used in the dishwasher, in the oven and on induction.
Colours look different on screens. The seller adds one photo in daylight and one photo next to a common object. Drawings made by a computer are allowed only as an extra picture and must be marked as such.
# 9. Safety
Shelves and wardrobes higher than 70 cm come with a wall fixing. The instructions explain in pictures how it is used. Lamps need the safety mark for electrical products. Glass doors must be made of safety glass. The seller keeps the test reports for five years and sends a copy within two working days when Seller Quality asks for it. A product without a valid report is hidden until the report arrives.
""",
    "GLO-001_company-glossary": """
# Notes on common mix-ups
GMV and net revenue are often mixed up in presentations. GMV shows how much customers ordered. Net revenue shows what stays with us. A month can have a high GMV and a low net revenue, for example when many orders come from sellers with a low commission. Always write which one you mean in the title of a chart.
Refund rate and return rate are not the same. The return rate counts parcels. The refund rate looks at money. A damaged item that the customer keeps creates a refund but no return. A return of a wrong item that is exchanged creates a return but no refund.
Active customers and repeat customers are counted in different periods. A person can be a repeat customer without being new, and an active customer may have ordered only once. Do not add the two numbers together.
First response time and solving time are also different. The first one ends with the first real answer. The second one ends when the customer agrees that the problem is solved, or when there has been no message for three days.
# How numbers are rounded
Shares are shown with one decimal place. Money is shown in full reais in tables and in thousands in charts. Averages are never rounded before they are used in the next step. When a total does not match the sum of the rounded parts, the total is right and a note explains the difference.
# How to ask for a new term
Write to the Data Team with the name of the term, one sentence that explains it, an example with numbers and the reports in which it will be used. The team answers within ten working days. It checks whether a similar term exists and whether the data is good enough. New terms start on the first day of a quarter, so that one quarter never has two meanings.
Old terms are not deleted. They get the note "no longer used" and a link to the new term. This helps when somebody reads an old report. The Data Team removes a term from all dashboards within thirty days after it has been replaced.
""",
    "HBK-SUP_support-handbook": """
# 9. Worked cases
Case A. A customer writes that a parcel has not arrived. Check the tracking page and the estimated date first. If the parcel is late but moving, give the new date and offer to write again. If there is no scan, look in the shipping policy for the number of days after which a search can start.
Case B. A customer is angry because the refund has not arrived. Look at the payment method and the date of the inspection. Explain the time for this method. If the time has passed, pass the case to Finance and tell the customer when you will write again.
Case C. A customer says that a lamp became very hot. This is danger to a person, so it is a P1 case. Ask the customer to unplug the lamp. Pass the case to the duty manager by phone, not by ticket. Do not discuss who is at fault.
Case D. A customer asks for the phone number of the seller. We do not share contact details. Offer the message tool on the order page and explain that the seller will answer there.
# 10. Writing style
Use the customer's name once. Write short sentences. Put the answer first and the reason after it. Do not use internal codes, such as reason codes or site codes, in a message to a customer. Do not write in capital letters. Read the message once before you send it and check the date and the amount.
Ready-made answers save time, but they must fit the question. Change at least the first sentence. When you see that a ready-made answer is wrong or old, tell the knowledge team on the same day.
# 11. Handover between shifts
Write open cases into the handover list fifteen minutes before the end of the shift. Name the customer, the promise that was made and the time of the next step. The next shift reads the list before it opens new cases. A promise to a customer stays valid, even if another agent made it.
# 12. Training
New agents listen to calls for one week and answer emails with help in the second week. Chat starts in the third week. Each agent has a talk with the team lead every month about three cases: one that went well, one that was difficult and one chosen by chance.
""",
    "CAT-LUM_lighting-product-codes": """
# 5. How a code is built
A code has three parts. The first part is the product group. The second part has four digits. The first two digits show the type: 22 is a table or floor lamp and 33 is a ceiling lamp. The last two digits are given in the order in which the products were added, so they do not show a size or a price. The third part shows the colour.
Two codes can look almost the same and still mean different products. When a customer sends only a part of a code, ask for a photo of the label under the base or on the ceiling plate. Do not guess, because a wrong shade cannot be used and has to come back.
# 6. Bulbs and voltage
All lamps in this list use the E27 socket, except the Sucupira chandelier, which uses the smaller E14 socket. Bulbs are not included, except for the Cedro reading lamp, which had a built-in light. All lamps work with 110 V and 220 V. The highest power is printed inside the shade. Customers who ask for a brighter lamp should choose a bulb with more lumen and not with more watt.
# 7. Spare parts
Shades for the Aroeira lamp can be ordered on their own. The black and the white version use the same frame, so the shades can be exchanged. Glass parts for the chandelier are sent in sets of three. The switch of the Ipê floor lamp is in the cable and can be replaced by the customer. For other repairs the customer sends the lamp to the supplier with the return label.
# 8. Adding a new product
The category manager checks the name, the photos, the safety mark and the weight of the packed parcel. The code is given by the system and may not be chosen by hand. After that the product is hidden for one day, so that the price and the stock can be checked. New colours of an existing lamp keep the four digits and get a new last letter.
When a product is taken out of the list, its page stays online for a year with the note "no longer sold", so that customers can still find the instructions and the warranty.
""",
    "CAT-KIT_kitchen-product-codes": """
# 5. How a code is built
A code has three parts. The first part is the product group. The second part has four digits. The first digit shows the type: 5 is for pans and pots and 6 is for small machines. The other digits are given in the order in which the products were added. The third part shows the size. For pans the size is the diameter in centimetres. For pots and machines it is the volume in litres.
Two codes can look almost the same and still mean different products. The stock pot and the casserole of the Barro line have the same volume but a different shape and lid. When a customer orders a new lid, ask for the full code.
# 6. Care
Serra pans are made of iron and must be dried at once after washing. They get better when a little oil is rubbed in after use. Barro pots are made of clay. Before the first use they are filled with water for two hours. They must not go from the fridge to a hot stove. Small machines are cleaned with a damp cloth, and only the removable parts go into the sink.
Rust on an iron pan is not a fault. The care leaflet explains how to remove it. A crack in a clay pot can be a fault or the result of a quick change of temperature. Ask when the crack was seen and how the pot was used before you open a case.
# 7. Spare parts
The glass jug and the filter of the Manhã coffee maker can be ordered on their own. The jug does not fit the kettle. The grinder has a small brush, which is under the lid. Handles for Serra pans are not sold as spare parts.
# 8. Adding a new product
The category manager checks the name, the photos, the safety mark and the weight of the packed parcel. Products that touch food need a certificate from the supplier. The code is given by the system and may not be chosen by hand. The stock site is chosen by the warehouse team and depends on where most customers for this type of product live. When the stock site changes, this list is updated within one week, and open orders are still sent from the old site.
""",
    "OPS-WHS_warehouse-directory": """
# 7. Receiving goods
Suppliers book a time for each truck at least two working days before. A truck without a booking waits until a gate is free. The team counts the boxes, opens one box of every product and compares it with the order. Damaged boxes are photographed on the truck, before they are unloaded, because later it is hard to show who caused the damage.
New stock is placed on a shelf on the same day. Every shelf has a code with the aisle, the section and the level. Heavy items go on the lowest level. Items that are often ordered together are placed close to each other. The office checks once per month which items have moved up or down in the sales list and changes their place.
# 8. Picking and packing
A picker gets a list with up to twelve orders. The scanner shows the shortest way through the aisles. When an item is missing, the picker marks it and continues; the shift lead looks for it. The packer scans each item again before the box is closed. This second scan finds most mistakes and must not be skipped, even on busy days.
Express orders have a red stripe on the list and are packed first. Orders for the same address are put together when all items are at the same site. Orders with items from two sites are sent as two parcels, and the customer is told in the shipping message.
# 9. Cleaning and waste
The aisles are cleaned at the end of each shift. Paper and wood are collected in separate containers. Returned items that cannot be sold are given to a local partner for repair or recycling. Batteries and lamps are collected in a closed box and picked up by a special company once per month.
# 10. Access
Every person needs a card. Cards open only the areas that belong to the role. Lost cards are blocked at once by the reception. Carriers stay in the loading area. Photos are allowed only for damage reports. Visitors sign the book, and the host brings them back to the reception at the end of the visit.
""",
}
