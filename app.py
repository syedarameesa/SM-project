from flask import Flask, render_template
import random

app = Flask(__name__)

@app.route('/')
def simulate():
    max_inventory = 100
    reorder_point = 50
    weeks = 20

    # Cost structure
    order_cost_per_order = 200
    shortage_cost_per_unit = 20

    # Demand & Lead Time Distributions
    demand_options = [10, 20, 30, 40]
    demand_probs = [0.3, 0.4, 0.2, 0.1]
    leadtime_options = [1, 2, 3]
    leadtime_probs = [0.3, 0.4, 0.3]

    # ---------- Demand Table ----------
    demand_table = []
    start = 1
    cumulative = 0
    for i, (val, prob) in enumerate(zip(demand_options, demand_probs)):
        cumulative += prob
        end = round(cumulative * 100)
        if end > 100:
            end = 100
        if i == len(demand_options) - 1:
            range_str = f"{start:02d}-00"
        else:
            range_str = f"{start:02d}-{end:02d}"
        demand_table.append({
            "Value": val,
            "Probability": prob,
            "Cumulative": round(cumulative, 2),
            "Range": range_str
        })
        start = end + 1 if end < 100 else 1

    # ---------- Lead Time Table ----------
    leadtime_table = []
    start = 1
    cumulative = 0
    for i, (val, prob) in enumerate(zip(leadtime_options, leadtime_probs)):
        cumulative += prob
        end = round(cumulative * 100)
        if end > 100:
            end = 100
        if i == len(leadtime_options) - 1:
            range_str = f"{start:02d}-00"
        else:
            range_str = f"{start:02d}-{end:02d}"
        leadtime_table.append({
            "Value": val,
            "Probability": prob,
            "Cumulative": round(cumulative, 2),
            "Range": range_str
        })
        start = end + 1 if end < 100 else 1

    # ---------- Simulation ----------
    inventory = max_inventory
    order_in_transit = False
    days_until_arrival = 0
    results = []

    total_shortage = 0
    num_orders = 0
    total_ending_inventory = 0

    for week in range(1, weeks + 1):
        if order_in_transit:
            days_until_arrival -= 1
            if days_until_arrival == 0:
                inventory = max_inventory
                order_in_transit = False

        beginning_inventory = inventory
        demand_rn = random.randint(1, 100)
        lead_rn = random.randint(1, 100)

        # Demand based on random number
        if demand_rn <= 30:
            demand = 10
        elif demand_rn <= 70:
            demand = 20
        elif demand_rn <= 90:
            demand = 30
        else:
            demand = 40

        if demand <= inventory:
            inventory -= demand
            shortage = 0
        else:
            shortage = demand - inventory
            inventory = 0

        order_qty = 0
        lead_time = "-"

        if inventory <= reorder_point and not order_in_transit:
            order_qty = max_inventory - inventory
            order_in_transit = True
            num_orders += 1
            if lead_rn <= 30:
                lead_time = 1
            elif lead_rn <= 70:
                lead_time = 2
            else:
                lead_time = 3
            days_until_arrival = lead_time

        total_shortage += shortage
        total_ending_inventory += inventory

        results.append({
            "Week": week,
            "BegInv": beginning_inventory,
            "DemandRN": demand_rn,
            "Demand": demand,
            "EndInv": inventory,
            "OrderQty": order_qty,
            "Shortage": shortage,
            "LeadRN": lead_rn,
            "LeadTime": lead_time,
            "DaysUntilArrive": days_until_arrival if order_in_transit else 0
        })

    # ---------- Cost Calculations ----------
    average_ending_inventory = total_ending_inventory / weeks
    total_ordering_cost = num_orders * order_cost_per_order
    total_shortage_cost = total_shortage * shortage_cost_per_unit
    total_average_weekly_cost = total_ordering_cost + total_shortage_cost

    # ---------- For Graph ----------
    weeks_list = [r["Week"] for r in results]
    end_inv_list = [r["EndInv"] for r in results]
    demand_list = [r["Demand"] for r in results]
    order_list = [r["OrderQty"] for r in results]

    return render_template(
        "index.html",
        demand_table=demand_table,
        leadtime_table=leadtime_table,
        results=results,
        weeks_list=weeks_list,
        end_inv_list=end_inv_list,
        demand_list=demand_list,
        order_list=order_list,
        avg_inv=round(average_ending_inventory, 2),
        total_cost=round(total_average_weekly_cost, 2),
        num_orders=num_orders,
        total_shortage=total_shortage
    )

if __name__ == "__main__":
    app.run(debug=True)
