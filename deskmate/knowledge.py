"""Help-centre articles for Northlane Broadband, an invented internet provider.

Each article: id, title, the policy text, the reply an agent may send, and the steps the agent should take.
"""
ARTICLES = [
    ("slow", "Slow internet speed", "Restart the router and test the speed with a cable. Speeds under half the plan for more than 24 hours qualify for a free technician visit. Wi-Fi is slower than a cable, especially far from the router.",
     "Sorry your connection is slow. Please restart the router and run a speed test with a cable. If you're still getting less than half your plan's speed after 24 hours, we'll send a technician free of charge.", ["Run a line test", "Offer a technician visit if the speed stays under half the plan"]),
    ("outage", "No connection or outage", "If the router's internet light is red there is no signal. Check the outage map first. Outages longer than 12 hours earn one day of credit for each day affected.",
     "I'm sorry you're offline. I'm checking for an outage in your area now. If it lasts more than 12 hours, you'll get one day of credit for each day affected.", ["Check the outage map", "Add the customer to outage updates"]),
    ("refund", "Refunds and billing mistakes", "Duplicate or wrong charges are refunded to the original payment method in 5 to 7 working days. Refunds above 5,000 rupees need a team lead.",
     "I'm sorry about that charge. Once we confirm it was a mistake, the refund goes back to your original payment method in 5 to 7 working days.", ["Compare the invoice with the payment history", "Get a team lead for refunds above ₹5,000"]),
    ("latefee", "Late payment fee", "Bills are due 15 days after the invoice date. A late fee of 100 rupees applies after a 3 day grace period. One late fee a year can be waived.",
     "Bills are due 15 days after the invoice date, with 3 extra days before the ₹100 late fee applies. We can waive one late fee a year, so let me check yours.", ["Check whether a fee was already waived this year"]),
    ("autopay", "Set up or stop automatic payment", "Automatic payment is turned on or off in the app under Billing. Changes must be made 2 days before the due date to affect the current bill.",
     "You can turn automatic payment on or off in the app under Billing. Make the change at least 2 days before your due date for it to apply to this bill.", ["Confirm the next due date"]),
    ("cancel", "Cancel the service", "Customers can cancel with 30 days' notice. Leaving within the first 12 months costs 1,500 rupees. The router must be returned within 14 days.",
     "You can cancel with 30 days' notice. If you're within your first 12 months there's a ₹1,500 fee, and the router needs to come back within 14 days.", ["Check the contract start date", "Ask why they are leaving"]),
    ("move", "Move the connection to a new home", "Moving is free once a year and takes 3 to 5 working days. The new address must be inside the coverage area.",
     "We can move your connection to your new home. It's free once a year and takes 3 to 5 working days, as long as we cover the new address.", ["Check coverage at the new address", "Book a moving date"]),
    ("upgrade", "Change to a different plan", "Upgrades start immediately and the price is adjusted for the rest of the month. Downgrades start on the next bill.",
     "You can change plans at any time. Upgrades start right away and we adjust this month's price. Downgrades start with your next bill.", ["Show the plans available at the address"]),
    ("wifi", "Change the Wi-Fi name or password", "Open the app, choose My Router, then Wi-Fi settings. Every device must be connected again after the change.",
     "Open the app, choose My Router, then Wi-Fi settings to change the name or password. You'll need to reconnect each device afterwards.", ["Offer to stay on the line while they reconnect"]),
    ("router", "Faulty or damaged router", "Routers that fail on their own are replaced free. Damage from water, drops or power surges costs 1,200 rupees. Replacement takes 2 working days.",
     "If the router failed on its own, we'll replace it free. Damage from water, a fall or a power surge costs ₹1,200. Either way, a replacement takes 2 working days.", ["Ask what happened to the router", "Order a replacement"]),
    ("technician", "Technician appointments", "Visits run from 9 am to 6 pm, Monday to Saturday. Appointments can be changed up to 4 hours before without charge.",
     "Technicians visit between 9 am and 6 pm, Monday to Saturday. You can change your appointment free up to 4 hours before.", ["Open the visit calendar"]),
    ("owner", "Change the account holder", "Both people must send photo ID. Unpaid bills must be cleared first. The change takes 2 working days.",
     "To change the account holder, both people need to send photo ID and any unpaid bills must be cleared. It then takes 2 working days.", ["Send the ID upload link", "Check for unpaid bills"]),
    ("invoice", "Copies of invoices", "Invoices for the last 24 months can be downloaded in the app under Billing, then History. GST invoices need a GST number on the account.",
     "You can download invoices for the last 24 months in the app under Billing, then History. For a GST invoice, we need your GST number on the account.", ["Add the GST number if the customer gives one"]),
    ("install", "New connection and installation", "Installation takes 3 working days after payment and costs 500 rupees. It is free with a 12 month plan. An adult must be at home.",
     "Installation happens within 3 working days of payment. It costs ₹500, or nothing with a 12-month plan. An adult needs to be home.", ["Check coverage", "Book an installation slot"]),
    ("pause", "Pause the service while away", "The connection can be paused for 1 to 3 months once a year. Pausing costs 99 rupees a month.",
     "You can pause your connection for 1 to 3 months, once a year, for ₹99 a month.", ["Set the pause and restart dates"]),
    ("static", "Static IP address", "A static IP address costs 200 rupees a month and is available on plans of 100 Mbps and above.",
     "A static IP address is ₹200 a month and works with plans of 100 Mbps and above.", ["Check the current plan speed"]),
]

# Messages where a wrong automatic answer could do harm. These always go to a person.
ALWAYS_HUMAN = {
    "legal": (r"\b(lawyer|legal action|sue|court|consumer forum|police)\b", "Mentions legal action"),
    "fraud": (r"\b(hacked|fraud|scam|stolen|someone else (?:is )?us(?:ing|ed)|unauthori[sz]ed)\b", "Possible fraud or account takeover"),
    "safety": (r"\b(electric shock|sparks?|smoke|burning|fire|injur\w+)\b", "Possible safety risk"),
}

# DEV sets the cutoff. TEST is only used to report. None marks a question the help centre cannot answer.
DEV = [
    ("pages take forever to load", "slow"), ("there is a red light and nothing works", "outage"), ("you charged me twice", "refund"),
    ("why is there an extra 100 on my bill for paying late", "latefee"), ("turn off autopay", "autopay"), ("i want to close my account", "cancel"),
    ("i am shifting to another house next week", "move"), ("i want a faster plan", "upgrade"), ("how to change my wifi password", "wifi"),
    ("my router is dead", "router"), ("can the technician come tomorrow instead", "technician"), ("transfer the account to my wife", "owner"),
    ("need my march invoice", "invoice"), ("how long does a new connection take", "install"), ("going abroad for two months can i pause it", "pause"), ("do you give a static ip", "static"),
    ("do you sell mobile phones", None), ("what is the capital of france", None), ("can i get a job at your company", None), ("my tv has no sound", None),
    ("which netflix show should i watch", None), ("do you offer home insurance", None), ("book me a flight", None), ("is it going to rain today", None),
]
TEST = [
    ("My download speed is terrible in the evening", "slow"), ("video calls keep lagging and buffering", "slow"), ("I'm paying for 200 Mbps but only getting 40", "slow"),
    ("internet has been down since morning", "outage"), ("no signal at all in our whole street", "outage"), ("will I get credit for the days I had no internet", "outage"),
    ("money was deducted two times from my card", "refund"), ("when will my refund arrive", "refund"), ("the bill has a wrong charge on it", "refund"),
    ("can you remove the late fee, I forgot to pay", "latefee"), ("what happens if I pay three days after the due date", "latefee"),
    ("how do I switch on automatic payments", "autopay"), ("stop taking money automatically every month", "autopay"),
    ("how much does it cost to leave before a year", "cancel"), ("please cancel my subscription", "cancel"), ("do I have to give the router back when I leave", "cancel"),
    ("we are moving to a new flat, can we take the internet with us", "move"), ("change of address for my connection", "move"),
    ("can I downgrade to a cheaper plan", "upgrade"), ("when does the new plan start if I upgrade today", "upgrade"),
    ("I forgot my wifi password", "wifi"), ("rename my wifi network", "wifi"),
    ("spilled water on the router", "router"), ("the box you gave us stopped turning on", "router"),
    ("what time will the engineer visit", "technician"), ("I need to reschedule my appointment", "technician"),
    ("my father passed away, put the connection in my name", "owner"), ("what ID do you need to change the account holder", "owner"),
    ("where can I download old bills", "invoice"), ("I need a GST invoice for my office", "invoice"),
    ("I want to get internet at my home, what does installation cost", "install"), ("does somebody need to be home for the installation", "install"),
    ("put my service on hold while I travel", "pause"), ("can I freeze the connection for a month", "pause"),
    ("I need a fixed IP for my office server", "static"), ("price of a static IP address", "static"),
    ("can you fix my laptop screen", None), ("do you have a store in Paris", None), ("tell me a joke", None), ("what's the cricket score", None),
    ("I'd like to order a pizza", None), ("how do I apply for a passport", None), ("do you provide electricity", None), ("can you help with my maths homework", None),
    ("who founded your company", None), ("is there a student discount", None), ("does the plan include hotstar", None), ("can I pay with bitcoin", None),
]
