"""Excel workbook with live formulas: change the inputs and tiers/summary recalculate."""
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.formatting.rule import CellIsRule
from config import *

d = pd.read_csv(REPORTS/"client_scorecard.csv").sort_values("profit", ascending=False)
wb = Workbook(); summ = wb.active; summ.title = "Summary"
a = wb.create_sheet("Assumptions"); s = wb.create_sheet("Client_Scorecard"); c = wb.create_sheet("Cluster_Profiles")
for row in [["Input (blue cells are editable)","Value"],["High Value: profit percentile at or above",0.80],["Low Value: annual profit below (USD)",2500]]:
    a.append(row)
for cell in (a["B2"],a["B3"]): cell.font=Font(name="Arial",color="0000FF"); cell.number_format="0%"
a["B3"].number_format="#,##0"
a["A5"]="Synthetic data. Revenue and cost cover Dec 2025 to Nov 2026, in USD."
s.append(["Client ID","Industry","Region","Segment","RFM","Revenue (USD)","Service cost (USD)","Profit (USD)","Margin","Profit percentile","Value tier","Recommended action"])
n = len(d)+1
for i, r in enumerate(d.itertuples(), 2):
    s.append([r.client_id, r.industry, r.region, r.segment, r.rfm_segment, round(r.revenue,2), round(r.cost,2),
        f"=F{i}-G{i}", f"=IF(F{i}=0,0,H{i}/F{i})", f"=(RANK(H{i},$H$2:$H${n},1)-1)/(COUNT($H$2:$H${n})-1)",
        f'=IF(H{i}<0,"Unprofitable",IF(J{i}>=Assumptions!$B$2,"High Value",IF(H{i}<Assumptions!$B$3,"Low Value","Mid Value")))',
        r.action])
    for col, fmt in zip("FGHIJ", ["#,##0","#,##0","#,##0;(#,##0)","0.0%","0.0%"]): s[f"{col}{i}"].number_format = fmt
s.conditional_formatting.add(f"H2:H{n}", CellIsRule(operator="lessThan", formula=["0"], fill=PatternFill("solid", fgColor="F4CCCC")))
rng = lambda col: f"Client_Scorecard!${col}$2:${col}${n}"
def block(title, col, keys):
    summ.append([title,"Clients","Revenue (USD)","Service cost (USD)","Profit (USD)","Margin"])
    head = summ.max_row
    for k in keys:
        i = summ.max_row+1
        summ.append([k, f"=COUNTIF({rng(col)},A{i})", f"=SUMIF({rng(col)},A{i},{rng('F')})",
                     f"=SUMIF({rng(col)},A{i},{rng('G')})", f"=C{i}-D{i}", f"=IF(C{i}=0,0,E{i}/C{i})"])
    i = summ.max_row+1
    summ.append(["Total"]+[f"=SUM({x}{head+1}:{x}{i-1})" for x in "BCDE"]+[f"=IF(C{i}=0,0,E{i}/C{i})"])
    for r in range(head+1, i+1):
        for x, fmt in zip("BCDEF", ["#,##0","#,##0","#,##0","#,##0;(#,##0)","0.0%"]): summ[f"{x}{r}"].number_format=fmt
    for cell in summ[i]: cell.font = Font(name="Arial", bold=True)
    summ.append([])
    return head
heads = [1]
block("Value tier","K",["High Value","Mid Value","Low Value","Unprofitable"])
heads.append(summ.max_row+1); block("ML segment","D",sorted(d.segment.unique()))
prof = pd.read_csv(REPORTS/"cluster_profiles.csv")
c.append(["Cluster","Segment","Clients","Median revenue","Median profit","Median margin","Median txns","Median recency (days)","Median balance","Median revenue trend","Total profit"])
for r in prof.itertuples(index=False): c.append(list(r))
for row in c.iter_rows(min_row=2):
    for cell, fmt in zip(row[3:], ["#,##0","#,##0","0.0%","#,##0","0","#,##0","0.0%","#,##0"]): cell.number_format=fmt
for ws in wb:
    for row in ws.iter_rows():
        for cell in row:
            if cell.font.color is None: cell.font = Font(name="Arial", bold=cell.font.bold)
    for col in "ABCDEFGHIJKL": ws.column_dimensions[col].width = 20
    ws.column_dimensions["A"].width = 42 if ws.title=="Assumptions" else 26
    ws.column_dimensions["L"].width = 36
for ws, rows in ((summ,heads),(a,[1]),(s,[1]),(c,[1])):
    for r in rows:
        for cell in ws[r]:
            cell.font=Font(name="Arial",bold=True,color="FFFFFF"); cell.fill=PatternFill("solid",fgColor="1F3864")
s.freeze_panes="B2"; s.auto_filter.ref=f"A1:L{n}"
wb.save(REPORTS/"client_profitability_report.xlsx")
