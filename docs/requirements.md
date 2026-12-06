# Requirements and KPI definition

## Stakeholder grid

Influence means the ability to change, approve, or block this analysis or the resulting operational action. Quadrants follow interest × influence.

| Stakeholder | Interest | Influence | Quadrant | Engagement action | Official-number ownership |
|---|---|---|---|---|---|
| Regional operations director | Cares a lot | Can change, approve or block it | Manage Closely | Confirm decision, target, and weekly review; approve any cluster-level pilot. | Owns the service target and decision; the brief names this role as KPI owner. |
| Dark-store managers | Cares a lot | Can change, approve or block it | Manage Closely | Review their cluster/hour results and validate staffing or process feasibility. | No official number assigned by the brief. |
| Rider-fleet lead | Cares a lot | Can change, approve or block it | Manage Closely | Co-design any time-banded rider-capacity trial and report feasibility. | No official number assigned by the brief. |
| Data and analytics team | Cares a lot | Can change, approve or block it | Manage Closely | Maintain the query, denominator, date logic, and weekly reconciliation. | Proposed steward of the canonical delivery-time field and official compliance calculation; confirm production ownership before operational use. |
| Finance team | Cares less | Can change, approve or block it | Keep Satisfied | Provide cost guardrails if a targeted staffing trial is approved. | Owns any official cost numbers, not this SLA metric. |
| Customer-support team | Cares a lot | Cannot change, approve or block it | Keep Informed | Share the weekly summary and receive feedback about recurring complaint patterns. | No official number assigned by the brief. |
| Marketing / promotions team | Cares less | Cannot change, approve or block it | Monitor | Notify only if the director elects to hold back promotions in a cell. | No official number assigned by the brief. |

The brief supplies role-level answers, not named individuals. Data/analytics is therefore a proposed source steward, not a claim about a real Blinkit employee. The regional operations director owns the KPI decision and target; no production system-of-record owner was named.

## Questions and playback

| Original question | Open, problem-focused rewrite | Why the original was poor |
|---|---|---|
| “Do you want a bar chart or a line chart?” | “What decision should the view help you make, and what pattern would make that decision clear?” | It prescribes a chart before clarifying the decision or evidence needed. |
| “Should it be real-time?” | “How soon after a change do you need the information in order to act in your weekly review?” | It suggests a costly cadence without exploring the decision frequency; the director says weekly is enough. |
| “Do you need every late order listed?” | “When a cluster misses the promise, what level of detail helps you choose an action and verify the result?” | It jumps to a row-level list rather than the actionable aggregate. |

**Playback.** You asked for a real-time list of every late order across all stores. What you need for the weekly review is a reliable way to see which dark-store cluster and hour band is missing the 10-minute promise, so you can target staffing or rider capacity—or hold back promotions—rather than adding riders everywhere. I will build a weekly, delivered-order compliance diagnostic by cluster, hour band, and category, with the definition fixed at 10 minutes inclusive, plus a focused summary and decision-ready specification. It will not be a real-time late-order monitor.

## Ask → Need → Build

| What was asked | What is needed | What will be built |
|---|---|---|
| “Real-time dashboard” | Know in the weekly review where action is needed, without daily monitoring. | Weekly views of compliance by cluster and hour band, plus daily trend context. |
| “Every late order across all stores” | Identify low-performing operating cells and compare them consistently. | A 24-cell ranking with delivered counts, compliance, and a focus-cell statistics workbook. |
| City-wide average | Check whether each cluster/hour combination meets the service bar. | KPI summary and filterable cell view against an 80% target. |
| Add riders everywhere | Direct a feasible, limited intervention to the weakest cells. | Evidence for the director and fleet lead to decide whether to test staffing/capacity changes or promotion limits. |

**Need statement:** The regional operations director needs to identify which cluster/hour band needs a staffing or promotion decision in the weekly review so that service resources can be directed to the cells missing the 10-minute promise.

## KPI definition

| Field | Definition |
|---|---|
| Name | Sub-10-Minute Compliance |
| Definition | Percentage of delivered orders completed within the promised 10 minutes, inclusive. |
| Question answered | What share of delivered orders arrived within 10 minutes for the selected period and segment? |
| Formula | `SUM(within_sla) * 100.0 / COUNT(delivery_minutes)` over delivered orders only; `within_sla = 1` when `delivery_minutes <= 10`, otherwise `0`. Cancelled orders have no delivery time and are excluded from both numerator and denominator. |
| Counted on | Delivered orders with a non-NULL delivery time. |
| Date used | `order_date`. |
| Cut by | City, cluster, hour band, and product category; the operational target is assessed for each cluster × hour-band cell. |
| Target | At least 80% in every cluster × hour-band cell. |
| Deadline | End of next quarter (2027-03-31 for this exercise's planning date). |
| Starting point | 79.01% overall for 2026-10-05 through 2026-11-01. |
| Owner | Regional operations director. |
| Source | `orders` table in `blinkit_sla.db`, generated for this simulated exercise. |

**Boundary note.** The inclusive rule is a decision, not a formatting detail: an order taking exactly 10 minutes counts. On this data, `delivery_minutes <= 10` gives 79.01% overall, while the strict `delivery_minutes < 10` alternative gives 57.75%—a 21.26 percentage-point difference. Keep the written rule aligned with the director's promise and never silently swap the boundary.

## Decision log

| Date | Decision | Roles agreeing | Why it matters |
|---|---|---|---|
| 2026-12-06 | Count exactly 10 minutes as on time (`<= 10`); exclude cancelled orders from compliance. | Regional operations director (rule and owner supplied in the brief); data/analytics (analysis definition). | Fixes the numerator and delivered-only denominator so SQL, workbook, and dashboard reconcile. |
| 2026-12-06 | Use a weekly review and evaluate the 80% target by cluster × hour band; do not build a real-time order-level monitor. | Regional operations director (frequency, target, and decision supplied in the brief); data/analytics (scope). | Keeps the work tied to the stated decision and avoids misleading city-wide averages or unnecessary refresh. |

These are role-level exercise decisions, not recorded approvals by named real people.

## Out of scope

- **Real-time monitoring or alerts:** the director says weekly is sufficient and cannot act daily.
- **A list of every late order:** the decision is where to intervene by cluster and hour, not case-by-case dispatch.
- **Causal attribution or proof that staffing changes improve compliance:** the simulated dataset has no rider availability, workload, route, inventory, weather, or intervention fields.
- **A live dashboard deployment:** only the written Tableau Public specification is part of the repository submission.
