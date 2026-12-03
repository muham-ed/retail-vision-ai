"""
Retail Vision AI - Automated SWOT & Sales Intelligence Reporter
Generates business SWOT insights and sales conversion metrics from raw vision telemetry.
"""

import json
from typing import Dict, Any

class AnalyticsReporter:
    def __init__(self, raw_telemetry: Dict[str, Any]):
        """
        Initialize with telemetry data from scenarios:
        - line_counter (in_count, out_count)
        - shelf_stoppage (engaged_shoppers, skipped_shoppers)
        - zone_dwell (average_dwell_time)
        - cashier_conversion (conversion_rate)
        """
        self.data = raw_telemetry

    def generate_swot_report(self) -> Dict[str, Any]:
        """
        Synthesizes vision telemetry into actionable SWOT business insights.
        """
        in_count = self.data.get("in_count", 0)
        conversion_rate = self.data.get("conversion_rate", 0.0)
        stoppage_count = self.data.get("shelf_stoppage_count", 0)
        dead_zones = self.data.get("dead_zones", [])

        strengths = []
        weaknesses = []
        opportunities = []
        threats = []

        # Strengths
        if in_count > 100:
            strengths.append(f"High customer footfall at entrance ({in_count} visitors recorded).")
        if conversion_rate > 25.0:
            strengths.append(f"Strong cashier conversion rate ({conversion_rate}%).")
        else:
            strengths.append("Consistent foot-traffic flow across primary store corridors.")

        # Weaknesses
        if conversion_rate < 15.0:
            weaknesses.append(f"Low conversion rate ({conversion_rate}%): High visitor traffic not translating to sales at checkout.")
        if stoppage_count > 0 and conversion_rate < 10.0:
            weaknesses.append("High shelf engagement without corresponding purchases (Pricing or product placement friction).")

        # Opportunities
        if dead_zones:
            opportunities.append(f"Reposition promotional displays in underutilized zones: {dead_zones}.")
        opportunities.append("Optimize cashier queue wait times during peak hours to prevent customer drop-off.")

        # Threats
        threats.append("Checkout queue congestion causing customer abandonment.")
        threats.append("Staff absence during peak shopping windows.")

        return {
            "SWOT_Analysis": {
                "Strengths": strengths,
                "Weaknesses": weaknesses,
                "Opportunities": opportunities,
                "Threats": threats
            },
            "Sales_Metrics": {
                "Total_Visitors": in_count,
                "Conversion_Rate_Pct": conversion_rate,
                "Shelf_Engagement_Events": stoppage_count
            }
        }

if __name__ == "__main__":
    sample_data = {
        "in_count": 450,
        "conversion_rate": 18.5,
        "shelf_stoppage_count": 82,
        "dead_zones": ["Aisle 4 - Rear Corner"]
    }
    reporter = AnalyticsReporter(sample_data)
    print(json.dumps(reporter.generate_swot_report(), indent=2, ensure_ascii=False))
