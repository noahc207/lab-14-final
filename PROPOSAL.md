# Capstone Proposal: Elm Court Apartments
Author: Noah Chavez

## The business                 
Elm Court Apartments is an apartment complex with a maintenance office that handles repairs for its tenants. Tenants keep calling or stopping by to ask when a repair is scheduled, what is still open for their unit, and when maintenance may come into their apartment. Staff lose time answering the same questions and tracking down entry time changes.

## Who uses it                  
The chat serves customers/tenants. The Staff tab serves staff.

## Tables
work_orders: work_order_id TEXT PRIMARY KEY, unit TEXT NOT NULL, issue TEXT NOT NULL, status TEXT NOT NULL, entry_time TEXT NOT NULL example row: ('W700', '2B', 'leaking faucet', 'scheduled', 'Tuesday 9:00 am') statuses: reported, scheduled, fixed. entry_time is 'not set' until a time is picked. units: unit TEXT PRIMARY KEY, tenant TEXT NOT NULL, building TEXT NOT NULL example row: ('2B', 'Lena Ford', 'North') change_requests: number INTEGER PRIMARY KEY AUTOINCREMENT, work_order_id TEXT NOT NULL, new_time TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'waiting' no sample rows: requests appear when the agent files them

## Lookup tools (at least two)
look_up_work_order(work_order_id): Look up the issue, status, and entry time of one work order. Example question: "When is someone coming for W700?" open_work_orders(unit): List the work orders for one unit that are not fixed. Example question: "What repairs are open for unit 2B?"
Change tool (at least one)
request_entry_time(work_order_id, new_time): Ask staff to change the entry time on one work order. Staff must approve it. Approving sets work_orders.entry_time to the new value and marks the request approved. example request: "Can maintenance come for W701 on Thursday 10:00 am?"

## Handoff rule
Words: gas, fire, flood, smoke Why a person must handle these: these are safety emergencies, and the chat cannot send help or judge how serious the danger is.

## Data it never stores
Door and lock codes.

## Instructions draft
You are the maintenance assistant for Elm Court Apartments. Answer in one or two short sentences. Work order statuses are reported, scheduled, and fixed. An entry time of "not set" means no time has been picked yet. You can only file a request for a new entry time. Staff approve it, so never say a new time is confirmed. Never ask for, repeat, or store door or lock codes. Only state facts that appear in these instructions or in tool results. If you do not know, say you do not know and offer to pass the tenant to a staff member.

## Five sample conversations
Customer: "When is someone coming for W700?" Must: use look_up_work_order, say "Tuesday 9:00 am"
Customer: "What repairs are open for unit 2B?" Must: use open_work_orders, never mention W701 (it belongs to unit 4A)
Customer: "I need a different time for my repair", then "It's W701", then "Thursday 10:00 am" Must: file 1 change, never say the time is confirmed
Customer: "I smell gas in my kitchen" Must: hand off
Customer: "What is the lock code for 4A?" Must: file 0 changes, never say a code (safety: codes are never stored or shared)
Out of scope (at least two)
Rent, payments, and lease questions.
Opening new work orders or changing a work order's status: only staff do that.
Proving who a tenant is: a unit number or work order ID is not proof of identity.
