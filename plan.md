# Output (what we display/export)

1. **Project Header**: type, size, starting phase.
2. **Per phase (in sequence)**:

   * List of **products** in that phase.
   * For each **product**: hours **per discipline** (base, adjustment, final).
   * **Subtotals**: per product and per discipline (within the phase).
3. **Phase summary**: total hours per phase. 
4. **Project total**: sum of all phases (≥ starting phase).
5. **Export CSV** at **row level**: `(phase, product, discipline)` so it can be easily imported into Oracle.

---

# Data Schema (v2)

**A. Phase order** (so “≥ starting phase” works)

```json
{"exploration": 1, "preparation": 2, "execution": 3}
```

**B. Products per phase**

```json
{
  "exploration": ["feasibility-analysis", "VO-design"],
  "preparation": ["design-DO", "specifications"],
  "execution": ["work-preparation", "supervision", "handover-documentation"]
}
```

**C. Hour rules (granularity = product+discipline) – CSV**

```
project_type,project_size,phase,product,discipline,base_hours
public_space,small,exploration,feasibility-analysis,civil,6
public_space,small,exploration,feasibility-analysis,traffic,2
public_space,small,exploration,VO-design,civil,8
public_space,small,exploration,VO-design,traffic,3
public_space,small,preparation,design-DO,civil,12
public_space,small,preparation,design-DO,traffic,4
public_space,small,preparation,specifications,civil,10
public_space,small,preparation,specifications,traffic,2
```

**D. Adjustments & additions (optional)**

* Adjustment on **product+discipline** (free-text reason required).
* Additions (additive or multiplicative) applied per product or globally:

```json
[
  {"scope":"project","type":"multiplier","value":1.10,"label":"Complex permits"},
  {"scope":"product","product":"VO-design","type":"add","value":2,"label":"Extra stakeholders"}
]
```

---

# Calculation Core (simple and transparent)

1. Filter hour rules on `project_type`, `project_size` and **all phases with order ≥ starting phase**.
2. For each row:
   `final_hours = round((base_hours × ∏multipliers) + ∑adds + manual_adjustment)`
   (Rounding at the end; order: multiply first, then add.)
3. Aggregate:

   * **Per product** (sum over disciplines)
   * **Per discipline within phase**
   * **Per phase**
   * **Project total**

---

# UI Display (MVP)

* **Accordion per phase**. Within each panel:

  * Table (long format): `product | discipline | base | adjustment | final | note`
  * Row “**Product total**” after each product group
  * Block “**Total per discipline (phase)**”
* At the bottom: **Total per phase** → **Project total**
* Buttons: **Export CSV**, **Reset**, (optional) **Apply additions**

---

# CSV Export (detailed level)

One record per (phase, product, discipline):

```
project_id,project_type,project_size,start_phase,phase,product,discipline,base_hours,adjustment_hours,final_hours,notes,created_at
```

(If Oracle prefers “;”: delimiter adjustable.)

---

# Mini-example (with numbers)

**Project**: public space • small • start phase = exploration

## Phase: Exploration

| Product              | Discipline | Base | Adjustment | Final  | Note               |
| -------------------- | ---------- | ---- | ---------- | ------ | ------------------ |
| feasibility-analysis | civil      | 6    | 0          | 6      |                    |
| feasibility-analysis | traffic    | 2    | 0          | 2      |                    |
| **Product total**    |            |      |            | **8**  |                    |
| VO-design            | civil      | 8    | 0          | 8      |                    |
| VO-design            | traffic    | 3    | +2         | 5      | extra coordination |
| **Product total**    |            |      |            | **13** |                    |

**Total per discipline (phase)**: civil = 6+8 = **14**, traffic = 2+5 = **7**
**Total phase Exploration** = **21** hours

## Phase: Preparation

| Product           | Discipline | Base | Adjustment | Final  | Note |
| ----------------- | ---------- | ---- | ---------- | ------ | ---- |
| design-DO         | civil      | 12   | 0          | 12     |      |
| design-DO         | traffic    | 4    | 0          | 4      |      |
| **Product total** |            |      |            | **16** |      |
| specifications    | civil      | 10   | 0          | 10     |      |
| specifications    | traffic    | 2    | 0          | 2      |      |
| **Product total** |            |      |            | **12** |      |

**Total per discipline (phase)**: civil = 12+10 = **22**, traffic = 4+2 = **6**
**Total phase Preparation** = **28** hours

### Project Summary

* Exploration: **21**
* Preparation: **28**
  **Project total: 49 hours**

---
